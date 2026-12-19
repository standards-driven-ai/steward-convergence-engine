"""steward-threads: the steward session's threads, so no ask or side idea is set down and lost (`guideline:threads`).

Notes each ask or side idea as a thread in the request where it came up, records what holds it, marks it merged or
closed, lists and counts a session's threads, and answers the stop guard's and the compaction hooks' questions. The
command contract: `pattern:steward-threads-commands`.

Exit codes: 0 done; 1 a hook failed (shown to the person, never a block); 2 refused.
"""

import argparse
import datetime
import json
import os
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import TextIO

from convergence_engine_kernel.errors import KernelError
from convergence_engine_kernel.group_configuration.reading import read_group_settings
from convergence_engine_kernel.identity import mint_time_ordered_uuid
from convergence_engine_kernel.machine_settings import host_uuid

from steward_convergence_engine.configuration.member_settings import write_member_setting
from steward_convergence_engine.configuration.preferences import (
    MANUAL_COMPACTION,
    manual_compaction_in,
    options_with_the_stewards,
)
from steward_convergence_engine.record_commits import CommitRecords, commit_records
from steward_convergence_engine.routing.group_workspace import RequestLogCheckout, open_request_log
from steward_convergence_engine.routing.operations import RoutingLog
from steward_convergence_engine.steward_root import STEWARD_ROOT
from steward_convergence_engine.threads.compaction import (
    after_compaction_context,
    opencode_compaction_instructions,
    pre_compact,
    steward_state,
)
from steward_convergence_engine.threads.guard import bound_request_logs, session_threads, threads_listing
from steward_convergence_engine.threads.ledger import open_threads_line
from steward_convergence_engine.threads.operations import (
    RecordedAs,
    close_thread,
    merge_thread,
    note_thread,
    record_thread,
    request_threads,
)
from steward_convergence_engine.threads.session_bindings import (
    HARNESS_SESSION_VARIABLES,
    BoundRequestLog,
    bind_request_log,
    harness_session_id,
    read_binding,
    remember_compaction_refused,
    remember_manual_compaction,
)

EXIT_HOOK_FAILED = 1
EXIT_REFUSED = 2
HOOKS = ("claude-code-pre-compact", "claude-code-session-start", "opencode-compaction", "opencode-context")
_UNBOUND = (
    f"steward-threads: no harness session variable is set ({', '.join(HARNESS_SESSION_VARIABLES)}), "
    "so the stop guard cannot hold this session to its threads; run steward-threads from the harness's own shell"
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="steward-threads", description=__doc__.split("\n\n")[0])
    parser.add_argument("--session-uuid", default="", help="the steward session, as steward-route open printed it")
    commands = parser.add_subparsers(dest="command", required=True)

    note = commands.add_parser("note", help="note an ask or side idea as a thread in the request where it came up")
    note.add_argument("--request", required=True)
    note.add_argument("--line", required=True, help="the thread, in one line")
    note.add_argument("--context", required=True, help="where it came up, so its context can be found")

    record = commands.add_parser("record", help="record what holds a noted thread: a backlog item, a request or an ask")
    record.add_argument("--request", required=True, help="the request the thread was noted in")
    record.add_argument("--thread", required=True)
    record.add_argument("--as", dest="destination", required=True, help="backlog-item, request or ask (registry:thread-destinations)")
    record.add_argument("--identifier", required=True, help="the backlog item's slug, the request's UUID or the ask's identifier")
    record.add_argument("--repository", default=None, help="for a backlog item: the slug of the repository holding it")

    merged = commands.add_parser("merged", help="mark a recorded thread merged")
    merged.add_argument("--request", required=True)
    merged.add_argument("--thread", required=True)
    merged.add_argument("--merged-in", required=True, help="the pull request or commit that merged it")

    close = commands.add_parser("close", help="close a thread that goes no further")
    close.add_argument("--request", required=True)
    close.add_argument("--thread", required=True)
    close.add_argument("--reason", required=True)

    listed = commands.add_parser("list", help="the open threads: this harness session's, or every one of a request's")
    listed.add_argument("--request", default=None, help="list every open thread of this request, whichever session noted it")

    commands.add_parser("count", help="the open-threads line a steward reply ends with")

    compaction = commands.add_parser(
        "manual-compaction", help="set the member's own choice of what a manual compaction does first, for this session at once"
    )
    compaction.add_argument("--set", dest="choice", required=True, help="refuse, save-then-compact or compact-without-saving")
    compaction.add_argument("--member-uuid", default=None, help="the member; by default, the one member of the session's requests")

    hook = commands.add_parser("hook", help="a harness hook: reads the hook's input on stdin")
    hook.add_argument("hook", choices=HOOKS)
    return parser


def _hook(root: Path, hook: str, stdin: TextIO, manual_compaction: Callable[[str | None], str]) -> int:
    """Run a harness hook. A failure is shown to the person and never read as a block."""
    try:
        given = json.load(stdin)
        harness_session = str(given["session_id"])
        found = session_threads(root, harness_session)
        if hook == "claude-code-pre-compact":
            binding = read_binding(root, harness_session)
            chosen = binding.manual_compaction or manual_compaction(found.member_uuid)
            answer = pre_compact(found, str(given.get("trigger", "")), binding.compaction_refused, chosen)
            if found.session_uuids and answer.compaction_refused != binding.compaction_refused:
                remember_compaction_refused(root, harness_session, answer.compaction_refused)
            print(answer.stdout, end="")
        elif hook == "opencode-compaction":
            print(opencode_compaction_instructions(found), end="")
        elif hook == "opencode-context":
            print(steward_state(found), end="")
        else:
            print(after_compaction_context(found), end="")
        return 0
    except (KernelError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"steward-threads hook {hook}: {error}", file=sys.stderr)
        return EXIT_HOOK_FAILED


def _set_manual_compaction(root: Path, environment: Mapping[str, str], choice: str, member_uuid: str | None, commit: CommitRecords) -> int:
    """Write the member's own `manual_compaction` on the request's side branch, and apply it to this session at once."""
    harness_session = harness_session_id(environment)
    if harness_session is None:
        print(_UNBOUND, file=sys.stderr)
        return EXIT_REFUSED
    bound = bound_request_logs(root, harness_session)
    member = member_uuid or session_threads(root, harness_session).member_uuid
    if not bound or member is None:
        print(
            "steward-threads: give --member-uuid; this session's requests do not name exactly one member"
            if bound
            else "steward-threads: this session has no request open; run it in a steward session that noted a thread",
            file=sys.stderr,
        )
        return EXIT_REFUSED
    written = write_member_setting(
        bound[-1].log_root.parent, member, MANUAL_COMPACTION, choice, options_with_the_stewards(STEWARD_ROOT), commit
    )
    remember_manual_compaction(root, harness_session, choice)
    print(f"manual compaction for member {member}: {choice}, applied to this session; committed in {written.name}")
    return 0


def _bind(root: Path, environment: Mapping[str, str], log: RoutingLog, request_uuid: str) -> None:
    harness_session = harness_session_id(environment)
    if harness_session is None:
        print(_UNBOUND, file=sys.stderr)
        return
    bind_request_log(root, harness_session, BoundRequestLog(log.session_uuid, request_uuid, log.log_root))


def main(
    argv: list[str] | None = None,
    now: Callable[[], datetime.datetime] = lambda: datetime.datetime.now(datetime.UTC),
    mint: Callable[[], str] = mint_time_ordered_uuid,
    open_log: Callable[[str], RequestLogCheckout] = open_request_log,
    root: Path = STEWARD_ROOT,
    environment: Mapping[str, str] = os.environ,
    stdin: TextIO = sys.stdin,
    manual_compaction: Callable[[str | None], str] = lambda member_uuid: manual_compaction_in(
        read_group_settings(STEWARD_ROOT, options_with_the_stewards(STEWARD_ROOT)).configuration, member_uuid
    ),
    commit: CommitRecords = commit_records,
) -> int:
    arguments = _parser().parse_args(argv)
    if arguments.command == "hook":
        return _hook(root, arguments.hook, stdin, manual_compaction)
    try:
        if arguments.command == "manual-compaction":
            return _set_manual_compaction(root, environment, arguments.choice, arguments.member_uuid, commit)
        if arguments.command == "count" or (arguments.command == "list" and arguments.request is None):
            harness_session = harness_session_id(environment)
            if harness_session is None:
                print(_UNBOUND + "; or give list --request", file=sys.stderr)
                return EXIT_REFUSED
            found = session_threads(root, harness_session)
            print(open_threads_line(found.threads))
            if arguments.command == "list" and (listing := threads_listing(found.threads)):
                print(listing)
            return 0
        request_log = open_log(arguments.request)
        log = RoutingLog(request_log.log_root, arguments.session_uuid, host_uuid(), now, mint, request_log.commit)
        if arguments.command == "list":
            threads = request_threads(log, arguments.request)
            print(open_threads_line(threads))
            if listing := threads_listing(threads):
                print(listing)
            return 0
        if arguments.command == "note":
            thread = note_thread(log, arguments.request, arguments.line, arguments.context)
            print(f"noted thread {thread} in request {arguments.request}")
        elif arguments.command == "record":
            recorded_as = RecordedAs(arguments.destination, arguments.identifier, arguments.repository)
            print(f"recorded thread {arguments.thread} ({record_thread(log, arguments.request, arguments.thread, recorded_as)})")
        elif arguments.command == "merged":
            print(f"merged thread {arguments.thread} ({merge_thread(log, arguments.request, arguments.thread, arguments.merged_in)})")
        else:
            print(f"closed thread {arguments.thread} ({close_thread(log, arguments.request, arguments.thread, arguments.reason)})")
        _bind(root, environment, log, arguments.request)
        return 0
    except (KernelError, OSError) as error:
        print(f"steward-threads: {error}", file=sys.stderr)
        return EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
