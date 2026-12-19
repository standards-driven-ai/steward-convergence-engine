"""The steward's thread use-cases: note a thread, record what holds it, mark it merged or closed, and read a session's
threads (`guideline:threads`; the command contract: `pattern:steward-threads-commands`).

Each move is a request-log event, written and committed as the routing events are (`routing.operations.write_event`).
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass

from convergence_engine_kernel.errors import InvalidArgument

from steward_convergence_engine.identifiers import require_ask_identifier, require_request_uuid
from steward_convergence_engine.registries import read_steward_vocabulary
from steward_convergence_engine.routing.operations import RoutingLog, require_opened_request, require_steward_session, write_event
from steward_convergence_engine.routing.request_log import read_events
from steward_convergence_engine.threads.ledger import (
    MOVES_FROM,
    THREAD_CLOSED,
    THREAD_MERGED,
    THREAD_NOTED,
    THREAD_RECORDED,
    Thread,
    fold_threads,
)

DESTINATIONS_REGISTRY = "thread-destinations"
BACKLOG_ITEM = "backlog-item"
REQUEST = "request"
ASK = "ask"
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _text(name: str, value: str) -> str:
    if not value.strip():
        raise InvalidArgument(f"{name} is empty")
    return value.strip()


def _one_line(name: str, value: str) -> str:
    text = _text(name, value)
    if "\n" in text:
        raise InvalidArgument(f"{name} is one line")
    return text


def note_thread(log: RoutingLog, request_uuid: str, line: str, context: str) -> str:
    """Note a thread in the request where it came up. Returns its identifier, a time-ordered UUID minted for it."""
    require_steward_session(log)
    require_opened_request(log, request_uuid)
    thread_uuid = log.mint()
    fields = {
        "event_kind": THREAD_NOTED,
        "request": request_uuid,
        "thread": thread_uuid,
        "line": _one_line("--line", line),
        "context": _text("--context", context),
    }
    write_event(log, request_uuid, fields)
    return thread_uuid


def _require_thread(log: RoutingLog, request_uuid: str, thread_uuid: str, moved_by: str) -> Thread:
    events = require_opened_request(log, request_uuid)
    found = fold_threads(events).get(thread_uuid)
    if found is None:
        raise InvalidArgument(f"request {request_uuid} has no thread {thread_uuid}")
    if found.state not in MOVES_FROM[moved_by]:
        allowed = " or ".join(MOVES_FROM[moved_by])
        raise InvalidArgument(f"thread {thread_uuid} is {found.state}; only a thread {allowed} can take {moved_by}")
    return found


@dataclass(frozen=True, slots=True)
class RecordedAs:
    destination: str  # a value from registry:thread-destinations
    identifier: str  # the backlog item's slug, the request's UUID or the ask's identifier
    repository: str | None  # the repository holding a backlog item; only for one


def recorded_as_fields(recorded_as: RecordedAs) -> dict[str, str]:
    """The `recorded_as` value, checked: what holds the thread, named so another session can find it."""
    destinations = read_steward_vocabulary(DESTINATIONS_REGISTRY)
    if recorded_as.destination not in destinations:
        raise InvalidArgument(f"--as `{recorded_as.destination}` is not one of {', '.join(sorted(destinations))}")
    identifier = _text("--identifier", recorded_as.identifier)
    if recorded_as.destination == BACKLOG_ITEM:
        if not _SLUG.match(identifier):
            raise InvalidArgument(f"--identifier `{identifier}` is not a backlog item's slug")
        if recorded_as.repository is None or not _SLUG.match(recorded_as.repository):
            raise InvalidArgument("--repository names the repository holding the backlog item, by its slug")
        return {"destination": BACKLOG_ITEM, "identifier": identifier, "repository": recorded_as.repository}
    if recorded_as.repository is not None:
        raise InvalidArgument("--repository is given only for a backlog item")
    if recorded_as.destination == REQUEST:
        require_request_uuid(identifier)
    else:
        require_ask_identifier(identifier)
    return {"destination": recorded_as.destination, "identifier": identifier}


def record_thread(log: RoutingLog, request_uuid: str, thread_uuid: str, recorded_as: RecordedAs) -> str:
    """Record what now holds a noted thread, with the context another session needs to resume it. Returns the event."""
    require_steward_session(log)
    _require_thread(log, request_uuid, thread_uuid, THREAD_RECORDED)
    fields = {"event_kind": THREAD_RECORDED, "request": request_uuid, "thread": thread_uuid, "recorded_as": recorded_as_fields(recorded_as)}
    return write_event(log, request_uuid, fields)


def merge_thread(log: RoutingLog, request_uuid: str, thread_uuid: str, merged_in: str) -> str:
    """Mark a recorded thread merged: the work that holds it reached its default branch. Returns the event."""
    require_steward_session(log)
    _require_thread(log, request_uuid, thread_uuid, THREAD_MERGED)
    fields = {"event_kind": THREAD_MERGED, "request": request_uuid, "thread": thread_uuid, "merged_in": _one_line("--merged-in", merged_in)}
    return write_event(log, request_uuid, fields)


def close_thread(log: RoutingLog, request_uuid: str, thread_uuid: str, reason: str) -> str:
    """Close a thread that will not be carried further, saying why. Returns the event."""
    require_steward_session(log)
    _require_thread(log, request_uuid, thread_uuid, THREAD_CLOSED)
    fields = {"event_kind": THREAD_CLOSED, "request": request_uuid, "thread": thread_uuid, "reason": _text("--reason", reason)}
    return write_event(log, request_uuid, fields)


def request_threads(log: RoutingLog, request_uuid: str) -> list[Thread]:
    """Every thread noted in the request, in the order noted."""
    return list(fold_threads(event.fields for event in read_events(log.log_root, request_uuid)).values())


def threads_of_sessions(threads: Sequence[Thread], session_uuids: Sequence[str]) -> list[Thread]:
    """The threads these steward sessions noted. Pure."""
    return [thread for thread in threads if thread.noted_by_session_uuid in session_uuids]
