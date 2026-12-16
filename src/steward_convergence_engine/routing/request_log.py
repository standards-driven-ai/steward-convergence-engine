"""The events of a request's stream in the request log, of the kinds `registry:request-log-event-kinds` lists.

Each event is one file, added and never edited: `{log}/events/{request}/{event_uuid}.yaml`, the event's UUID
time-ordered so the directory lists in the order events happened (`guideline:reception-and-the-request-log`
§ The Request Log; the fields: `pattern:request-log-event`). Events name the session that wrote them by its
`session_uuid`, never a path or a harness's own identifier.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from convergence_engine_kernel.atomic_files import create_atomically
from convergence_engine_kernel.errors import InvalidArgument, MalformedRecord
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.yaml_loading import YAMLError, load_yaml

from steward_convergence_engine.identifiers import require_request_uuid
from steward_convergence_engine.registries import read_steward_vocabulary

EVENTS = "events"
EVENT_KINDS_REGISTRY = "request-log-event-kinds"
REQUEST_OPENED = "request-opened"
ROUTING_DECISION = "routing-decision"
ROUTING_CORRECTION = "routing-correction"
UNPRODUCED_KIND = "unproduced-kind"
RUN_STARTED = "run-started"
RUN_STOPPED = "run-stopped"


def event_kinds() -> frozenset[str]:
    """The event kinds `registry:request-log-event-kinds` lists."""
    return read_steward_vocabulary(EVENT_KINDS_REGISTRY)


@dataclass(frozen=True, slots=True)
class LoggedEvent:
    event_uuid: str
    event_kind: str
    fields: dict[str, Any]


def _directory(log_root: Path, request_uuid: str) -> Path:
    require_request_uuid(request_uuid)
    return log_root / EVENTS / request_uuid


def add_event(log_root: Path, request_uuid: str, fields: dict[str, Any]) -> Path:
    """Write one event; its `event_uuid` names the file, so an event is never written twice."""
    event_uuid = fields["event_uuid"]
    if uuid_version(event_uuid) != 7:
        raise InvalidArgument(f"an event's identifier is a time-ordered UUID, not `{event_uuid}`")
    if fields.get("event_kind") not in event_kinds():
        raise InvalidArgument(f"`{fields.get('event_kind')}` is not in registry:{EVENT_KINDS_REGISTRY}")
    path = _directory(log_root, request_uuid) / f"{event_uuid}.yaml"
    create_atomically(path, yaml.safe_dump(fields, sort_keys=False, allow_unicode=True))
    return path


def read_events(log_root: Path, request_uuid: str) -> list[LoggedEvent]:
    """The request's events in the order they happened; an unreadable event is refused, never skipped."""
    directory = _directory(log_root, request_uuid)
    if not directory.is_dir():
        return []
    events = []
    for path in sorted(directory.glob("*.yaml")):
        try:
            fields = load_yaml(path.read_text(encoding="utf-8"))
        except YAMLError as error:
            raise MalformedRecord(
                f"the event {path.name} of request {request_uuid} does not parse: {str(error).splitlines()[0]}"
            ) from error
        if not isinstance(fields, dict) or fields.get("event_uuid") != path.stem or not isinstance(fields.get("event_kind"), str):
            raise MalformedRecord(f"the event {path.name} of request {request_uuid} is not an event: it lacks its event_uuid or event_kind")
        if fields["event_kind"] not in event_kinds():
            raise MalformedRecord(f"the event {path.name} of request {request_uuid} has a kind not in registry:{EVENT_KINDS_REGISTRY}")
        events.append(LoggedEvent(fields["event_uuid"], fields["event_kind"], fields))
    return events
