"""steward-route: what a routing decision needs, and its record in the request log (`guideline:routing` § The Routing Tool).

The steward session decides how each ask is routed; this tool lists the engines and the result kinds they produce, opens
requests, records each routing decision, each ask no engine produces and each correction, and starts, lists and stops
the engines' sessions. The command contract: `pattern:steward-route-commands`.

Exit codes: 0 done; 2 refused (an argument, the log, or a group workspace that is not named); 3 no catalogued engine
produces the result kind: the ask was recorded as unproduced and goes to the member.
"""

import argparse
import datetime
import sys
from collections.abc import Callable
from pathlib import Path

from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.errors import KernelError
from convergence_engine_kernel.identity import mint_standing_uuid, mint_time_ordered_uuid

from steward_convergence_engine.record_commits import CommitRecords, commit_records
from steward_convergence_engine.routing.catalog import routable_engines
from steward_convergence_engine.routing.engine_sessions import (
    HARNESS_COMMANDS,
    RunCommand,
    list_engine_sessions,
    run_in_session_host,
    start_engine_session,
    stop_engine_session,
)
from steward_convergence_engine.routing.group_workspace import (
    REQUEST_LOG_DIRECTORY,
    group_workspace_root,
    named_group_workspace,
    register_workspace,
    request_log_root,
    set_group_workspace,
    workspace_uuid_at,
)
from steward_convergence_engine.routing.operations import (
    Confirmation,
    NoEngineProducesKind,
    RoutingCorrection,
    RoutingDecision,
    RoutingLog,
    SecondClassification,
    correct_routing,
    open_request,
    record_routing,
)

EXIT_REFUSED = 2
EXIT_NO_ENGINE = 3


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="steward-route", description=__doc__.split("\n\n")[0])
    parser.add_argument("--cache", type=Path, default=None, help=f"the engine catalog cache (default: {cache.default_cache_path()})")
    parser.add_argument(
        "--session-uuid", default="", help="the steward session writing, as open printed it (open mints one when it is not given)"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("catalog", help="every catalogued engine and the result kinds it produces")

    # TODO(kernel-pin): once the kernel names the group workspace in its own machine setting, these pass through to its command.
    workspace = commands.add_parser("workspace", help="the group workspace this machine's steward records in")
    workspace_commands = workspace.add_subparsers(dest="workspace_command", required=True)
    workspace_commands.add_parser("show", help="the group workspace named, where it was named, and its request log")
    set_group = workspace_commands.add_parser(
        "set-group", help="name the group workspace in this machine's steward setting; a checkout is also listed in the machine directory"
    )
    set_group.add_argument("workspace", help="the group workspace's checkout, or its workspace_uuid when the machine directory lists it")

    opened = commands.add_parser(
        "open", help="open a request in the group workspace's request log; prints its identifier and the session's UUID"
    )
    opened.add_argument("--summary", required=True, help="the request's intent, in one line")
    opened.add_argument("--participant", action="append", default=[], required=True, help="a participant's member_uuid (repeat)")
    opened.add_argument("--conversation", required=True, help="where the request's conversation is happening")

    record = commands.add_parser("record", help="record one routing decision for an ask")
    record.add_argument("--request", required=True)
    record.add_argument("--ask", default=None, help="the ask's identifier when it was routed before (default: a new ask)")
    record.add_argument("--asked", required=True, help="the ask in the member's own words")
    record.add_argument("--restated", required=True, help="the ask restated as intent")
    record.add_argument("--confirmed-by", default=None, help="when the member confirmed the restatement: their member_uuid")
    record.add_argument("--confirmation", default=None, help="when the member confirmed the restatement: their words")
    record.add_argument("--result-kind", required=True, help="the result kind the ask was classified to")
    record.add_argument("--engine", default=None, help="the slug of the engine chosen (left out when no engine produces the kind)")
    record.add_argument("--reason", required=True, help="why this kind and this engine")
    record.add_argument("--second-kind", default=None, help="a second classifier's result kind, when one ran")
    record.add_argument("--second-classifier", default=None, help="what produced the second classification")

    correct = commands.add_parser("correct", help="record a member's correction of a routing decision (a misroute)")
    correct.add_argument("--request", required=True)
    correct.add_argument("--decision", required=True, help="the event_uuid of the routing decision corrected")
    correct.add_argument("--result-kind", required=True, help="the result kind it is corrected to")
    correct.add_argument("--engine", required=True, help="the engine it is corrected to")
    correct.add_argument("--reason", required=True)
    correct.add_argument("--corrected-by", required=True, help="the member_uuid of the member who corrected it")

    start = commands.add_parser("start", help="start the engine's session for the request in the session host; prints how to attach")
    start.add_argument("--request", required=True)
    start.add_argument("--engine", required=True)
    start.add_argument("--harness", default="claude-code", choices=sorted(HARNESS_COMMANDS))

    sessions = commands.add_parser("sessions", help="the request's engine sessions the session host is running, and how to attach")
    sessions.add_argument("--request", required=True)

    stop = commands.add_parser("stop", help="stop an engine's session for the request")
    stop.add_argument("--request", required=True)
    stop.add_argument("--engine", required=True)
    stop.add_argument("--reason", required=True)
    return parser


def _show_group_workspace() -> None:
    named = named_group_workspace()
    print(f"group workspace {named.workspace_uuid} (named in {named.named_by})")
    root = group_workspace_root(named.workspace_uuid)
    print(f"  checkout: {root}")
    print(f"  request log: {root / REQUEST_LOG_DIRECTORY}")


def _workspace(arguments: argparse.Namespace) -> int:
    if arguments.workspace_command == "set-group":
        target = Path(arguments.workspace).expanduser()
        if target.is_dir():
            checkout = target.resolve()
            workspace_uuid = workspace_uuid_at(checkout)
            if register_workspace(workspace_uuid, checkout):
                print(f"listed workspace {workspace_uuid} at {checkout} in this machine's workspace directory")
        else:
            workspace_uuid = arguments.workspace
        print(f"named the group workspace in {set_group_workspace(workspace_uuid)}")
    _show_group_workspace()
    return 0


def main(
    argv: list[str] | None = None,
    now: Callable[[], datetime.datetime] = lambda: datetime.datetime.now(datetime.UTC),
    mint: Callable[[], str] = mint_time_ordered_uuid,
    mint_session: Callable[[], str] = mint_standing_uuid,
    commit: CommitRecords = commit_records,
    run_command: RunCommand = run_in_session_host,
) -> int:
    arguments = _parser().parse_args(argv)
    try:
        if arguments.command == "workspace":
            return _workspace(arguments)
        if arguments.command == "sessions":
            hosted = list_engine_sessions(arguments.request, run_command)
            if not hosted:
                print(f"no engine session is running for request {arguments.request}")
            for session in hosted:
                state = "attached" if session.attached else "detached"
                print(f"{session.engine}: {session.host_session} ({state}); attach: {session.attach_command}")
            return 0
        conn = cache.open_cache(arguments.cache or cache.default_cache_path())
        engines = routable_engines(conn)
        if arguments.command == "catalog":
            if not engines:
                print("no engine is catalogued on this machine; add one with engine-catalog read-engine or engine-catalog fetch")
            for engine in engines:
                kinds = ", ".join(engine.produced_result_kinds) or "(none)"
                print(f"{engine.engine_slug}: {kinds}  [{engine.repository} at {engine.commit[:12]}]")
            return 0
        if arguments.command == "record":
            for paired in (("second_kind", "second_classifier"), ("confirmed_by", "confirmation")):
                if (getattr(arguments, paired[0]) is None) != (getattr(arguments, paired[1]) is None):
                    flags = " and ".join(f"--{name.replace('_', '-')}" for name in paired)
                    print(f"steward-route: give {flags} together", file=sys.stderr)
                    return EXIT_REFUSED
        session_uuid = arguments.session_uuid or (mint_session() if arguments.command == "open" else "")
        log = RoutingLog(request_log_root(), session_uuid, now, mint, commit)
        if arguments.command == "open":
            request = open_request(log, arguments.summary, arguments.participant, arguments.conversation)
            print(
                f"opened request {request} in {log.log_root}\nsession {session_uuid}: pass --session-uuid {session_uuid} to later commands"
            )
        elif arguments.command == "record":
            second = SecondClassification(arguments.second_kind, arguments.second_classifier) if arguments.second_kind else None
            confirmation = Confirmation(arguments.confirmed_by, arguments.confirmation) if arguments.confirmed_by else None
            decision = RoutingDecision(
                arguments.request,
                arguments.ask,
                arguments.asked,
                arguments.restated,
                arguments.result_kind,
                arguments.engine,
                arguments.reason,
                confirmation,
                second,
            )
            recorded = record_routing(log, engines, decision)
            print(
                f"routed ask {recorded.ask} ({arguments.result_kind}) to {arguments.engine}; "
                f"engines producing it: {', '.join(recorded.engines_producing_kind)}; decision {recorded.event_uuid}\n"
                f"report it to the member: ask, result kind, engine, and why: {arguments.reason}"
            )
        elif arguments.command == "correct":
            correction = RoutingCorrection(
                arguments.request, arguments.decision, arguments.result_kind, arguments.engine, arguments.reason, arguments.corrected_by
            )
            print(f"recorded correction {correct_routing(log, engines, correction)} (a misroute)")
        elif arguments.command == "stop":
            stopped = stop_engine_session(log, arguments.request, arguments.engine, arguments.reason, run_command)
            print(f"stopped {arguments.engine} for request {arguments.request} ({stopped})")
        else:
            started = start_engine_session(log, engines, arguments.request, arguments.engine, arguments.harness, run_command)
            print(
                f"started {arguments.engine} for request {arguments.request} (run {started.event_uuid}); attach: {started.attach_command}"
            )
        return 0
    except NoEngineProducesKind as error:
        print(f"steward-route: {error}", file=sys.stderr)
        return EXIT_NO_ENGINE
    except (KernelError, OSError) as error:
        print(f"steward-route: {error}", file=sys.stderr)
        return EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
