"""steward-messages: the steward's side of the message queue for one request (`guideline:messages-between-steward-and-engines`).

Exit codes: 0 done; 2 refused (an argument, a message, or a session that does not hold the request).
"""

import argparse
import datetime
import shlex
import sys
from collections.abc import Callable
from pathlib import Path

from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.errors import KernelError
from convergence_engine_kernel.identity import mint_time_ordered_uuid
from convergence_engine_kernel.machine_settings import host_uuid
from convergence_engine_kernel.messages.operations import ACTED_ON, DEFERRED

from steward_convergence_engine.messages.holders import take_hold
from steward_convergence_engine.messages.steward_mail import (
    StewardSession,
    acknowledge,
    ask_back,
    engine_session_environment,
    read_engine_mail,
    send_to_engine,
)
from steward_convergence_engine.record_commits import CommitRecords, commit_records
from steward_convergence_engine.routing.catalog import require_catalogued, routable_engines
from steward_convergence_engine.routing.group_workspace import request_log_root

EXIT_REFUSED = 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="steward-messages", description="The steward's side of one request's message queue.")
    parser.add_argument("--request", required=True, help="the request's identifier")
    parser.add_argument(
        "--session-uuid", default="", help="the steward session acting, as steward-route open printed it; it must hold the request to write"
    )
    parser.add_argument(
        "--cache", type=Path, default=None, help=f"the engine catalog cache that send checks (default: {cache.default_cache_path()})"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("environment", help="print what an engine session for this request is started with")
    commands.add_parser("hold", help="take the hold of the request, raising its epoch when another session held it")
    commands.add_parser("mail", help="print engines' unread messages: routable, to ask back, rejected, and any gap")
    for name, note in (("ack", "--note"), ("defer", "--reason")):
        command = commands.add_parser(name, help=f"acknowledge an engine's message as {'acted on' if name == 'ack' else 'deferred'}")
        command.add_argument("engine")
        command.add_argument("message")
        command.add_argument(note, dest="note", required=True)
    send = commands.add_parser("send", help="send a steward kind to an engine, carrying the holder epoch")
    send.add_argument("engine")
    send.add_argument("kind")
    send.add_argument("--body", required=True)
    send.add_argument("--ask", default=None)
    send.add_argument("--reply-to", default=None)
    back = commands.add_parser("ask-back", help="answer a message that failed the framing check with a question; it is not routed")
    back.add_argument("engine")
    back.add_argument("message")
    back.add_argument("--question", required=True)
    return parser


def main(
    argv: list[str] | None = None,
    now: Callable[[], datetime.datetime] = lambda: datetime.datetime.now(datetime.UTC),
    mint: Callable[[], str] = mint_time_ordered_uuid,
    locate_log_root: Callable[[], Path] = request_log_root,
    commit: CommitRecords = commit_records,
) -> int:
    arguments = _parser().parse_args(argv)
    try:
        session = StewardSession(locate_log_root(), arguments.request, arguments.session_uuid, now, mint, commit)
        if arguments.command == "environment":
            for name, value in engine_session_environment(session).items():
                print(f"{name}={shlex.quote(value)}")
        elif arguments.command == "hold":
            held = take_hold(session.log_root, session.request, session.session_uuid, host_uuid(), now, mint, commit)
            print(f"holds request {session.request} at epoch {held.epoch}")
        elif arguments.command == "mail":
            mail = read_engine_mail(session)
            for engine, message_uuid, why in mail.rejected:
                print(f"rejected {engine} {message_uuid}: {why}")
            for engine, gap in mail.gaps.items():
                print(f"{engine}: sequence {gap} has not arrived; its later messages wait")
            for message in mail.ask_back:
                print(f"ASK BACK (framing_check: failed; not routed) {message.engine}:\n{message.stored.text.rstrip()}\n")
            for message in mail.routable:
                print(f"{message.engine}:\n{message.stored.text.rstrip()}\n")
            if not (mail.routable or mail.ask_back):
                print("no unread messages")
        elif arguments.command in ("ack", "defer"):
            outcome = ACTED_ON if arguments.command == "ack" else DEFERRED
            acknowledge(session, arguments.engine, arguments.message, outcome, arguments.note)
        elif arguments.command == "send":
            require_catalogued(routable_engines(cache.open_cache(arguments.cache or cache.default_cache_path())), arguments.engine)
            sent = send_to_engine(session, arguments.engine, arguments.kind, arguments.body, arguments.ask, arguments.reply_to)
            print(f"sent {sent.message_uuid} (sequence {sent.sequence})")
        else:
            print(f"asked back in {ask_back(session, arguments.engine, arguments.message, arguments.question)}")
        return 0
    except (KernelError, OSError) as error:
        print(f"steward-messages: {error}", file=sys.stderr)
        return EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
