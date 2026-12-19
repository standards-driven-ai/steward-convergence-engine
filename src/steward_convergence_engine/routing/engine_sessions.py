"""Engine sessions in the session host: start one for a request, list a request's, and stop one, recording each start
and stop in the request log (`guideline:engine-sessions` § Running a Session; the commands:
`pattern:steward-route-commands`).

The session host is tmux. Each engine's session for a request is named `{engine}-{the request's last twelve
characters}`, so a request's sessions are found by that suffix.

Effects: runs the session host's commands, through the runner given.
"""

import shlex
import subprocess
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from convergence_engine_kernel.discovery.sources import is_remote
from convergence_engine_kernel.errors import InvalidArgument, KernelError

from steward_convergence_engine.messages.holders import require_holder
from steward_convergence_engine.messages.steward_mail import StewardSession, engine_session_environment
from steward_convergence_engine.routing.catalog import RoutableEngine, require_catalogued
from steward_convergence_engine.routing.operations import RoutingLog, require_opened_request, require_steward_session, write_event
from steward_convergence_engine.routing.request_log import RUN_STARTED, RUN_STOPPED

# The harness command an engine session is started with: interactive, in auto mode (`guideline:engine-sessions`).
HARNESS_COMMANDS = {"claude-code": ["claude", "--permission-mode", "auto"], "opencode": ["opencode"]}
SESSION_HOST = "tmux"
_NO_SERVER = "no server running"  # what tmux says when it hosts no session at all

RunCommand = Callable[[Sequence[str]], str]  # runs a session host's command; returns what it printed


class SessionHostRefused(KernelError):
    """The session host refused a command: what it said is the message."""


def run_in_session_host(command: Sequence[str]) -> str:
    """Run a session host's command and return what it printed; a refusal is raised with what the host said."""
    done = subprocess.run(list(command), capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise SessionHostRefused(f"{command[0]} refused: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout


def host_session_name(engine: str, request_uuid: str) -> str:
    return f"{engine}-{request_uuid[-12:]}"


def attach_command(host_session: str) -> str:
    return shlex.join([SESSION_HOST, "attach", "-t", host_session])


@dataclass(frozen=True, slots=True)
class StartedSession:
    event_uuid: str
    attach_command: str


def start_engine_session(
    log: RoutingLog, engines: list[RoutableEngine], request_uuid: str, engine: str, harness: str, run_command: RunCommand
) -> StartedSession:
    """Start the engine's session for the request, detached, in its checkout, with the environment that lets it find the
    request's message queue; record the run with its harness command. Only the session holding the request starts one
    (`decision:2026-12-03-one-steward-session-holds-a-request`). Returns the command that attaches to it."""
    require_steward_session(log)
    require_opened_request(log, request_uuid)
    require_holder(log.log_root, request_uuid, log.session_uuid)
    found = require_catalogued(engines, engine)
    if is_remote(found.repository):
        raise InvalidArgument(
            f"engine `{engine}` is catalogued from {found.repository}, not a local checkout; clone it and read-engine the clone"
        )
    if harness not in HARNESS_COMMANDS:
        raise InvalidArgument(f"harness `{harness}` is not one of {', '.join(sorted(HARNESS_COMMANDS))}")
    session = StewardSession(log.log_root, request_uuid, log.session_uuid, log.now, log.mint, log.commit)
    assignments = [f"{name}={value}" for name, value in engine_session_environment(session).items()]
    host_session = host_session_name(engine, request_uuid)
    harness_command = HARNESS_COMMANDS[harness]
    run_command([SESSION_HOST, "new-session", "-d", "-s", host_session, "-c", found.repository, "env", *assignments, *harness_command])
    fields = {
        "event_kind": RUN_STARTED,
        "request": request_uuid,
        "engine": engine,
        "harness": harness,
        "harness_command": harness_command,
        "session_host": SESSION_HOST,
    }
    return StartedSession(write_event(log, request_uuid, fields), attach_command(host_session))


@dataclass(frozen=True, slots=True)
class HostedSession:
    host_session: str
    engine: str
    attached: bool  # whether a person is attached to it now
    attach_command: str


def list_engine_sessions(request_uuid: str, run_command: RunCommand) -> list[HostedSession]:
    """The request's engine sessions the session host is running, by name."""
    suffix = f"-{request_uuid[-12:]}"
    try:
        listed = run_command([SESSION_HOST, "list-sessions", "-F", "#{session_name}\t#{session_attached}"])
    except SessionHostRefused as refused:
        if _NO_SERVER in str(refused):
            return []
        raise
    sessions = []
    for line in listed.splitlines():
        name, _, attached = line.partition("\t")
        if name.endswith(suffix):
            sessions.append(HostedSession(name, name.removesuffix(suffix), attached not in ("", "0"), attach_command(name)))
    return sessions


def stop_engine_session(log: RoutingLog, request_uuid: str, engine: str, reason: str, run_command: RunCommand) -> str:
    """Stop the engine's session for the request and record it. Refused when the request has no run of that engine, or
    the session does not hold the request. Returns the event's UUID."""
    require_steward_session(log)
    events = require_opened_request(log, request_uuid)
    require_holder(log.log_root, request_uuid, log.session_uuid)
    if not any(fields["event_kind"] == RUN_STARTED and fields.get("engine") == engine for fields in events):
        raise InvalidArgument(f"request {request_uuid} has no run of `{engine}` to stop")
    if not reason.strip():
        raise InvalidArgument("--reason says why the session is stopped")
    run_command([SESSION_HOST, "kill-session", "-t", host_session_name(engine, request_uuid)])
    fields = {"event_kind": RUN_STOPPED, "request": request_uuid, "engine": engine, "reason": reason.strip(), "session_host": SESSION_HOST}
    return write_event(log, request_uuid, fields)
