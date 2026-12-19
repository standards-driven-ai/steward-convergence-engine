"""Which steward session holds a request, and the request's holder epoch.

Each change of holder is an event in the request log, named and taken as `guideline:messages-between-steward-and-engines`
§ The Steward's Tool (`hold`) says. The highest epoch names the holder. Two events at one epoch, which only hosts'
merged records could hold, are refused as unresolved (`backlog:distributed-steward-engine-messaging`).
"""

import datetime
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml
from convergence_engine_kernel.atomic_files import create_atomically, exclusive_lock
from convergence_engine_kernel.errors import InvalidArgument, KernelError

from steward_convergence_engine.identifiers import require_request_uuid, require_session_uuid
from steward_convergence_engine.record_commits import CommitRecords

HOLDERS = "holders"
_HOLDER_EVENT_NAME = re.compile(r"^\d{6}-[0-9a-f-]{36}\.yaml$")


class NotTheHolder(KernelError):
    """The session acting on a request is not its holder: another session took the hold at a newer epoch."""


@dataclass(frozen=True)
class Holder:
    epoch: int
    session_uuid: str


def _directory(log_root: Path, request_uuid: str) -> Path:
    require_request_uuid(request_uuid)
    return log_root / HOLDERS / request_uuid


def current_holder(log_root: Path, request_uuid: str) -> Holder | None:
    directory = _directory(log_root, request_uuid)
    names = sorted(path.name for path in directory.iterdir() if _HOLDER_EVENT_NAME.match(path.name)) if directory.is_dir() else []
    if not names:
        return None
    epoch = names[-1][:6]
    at_epoch = [name for name in names if name.startswith(epoch)]
    if len(at_epoch) > 1:
        raise InvalidArgument(
            f"request {request_uuid} has {len(at_epoch)} holder events at epoch {int(epoch)}; "
            "which one holds is not resolved across hosts (backlog:distributed-steward-engine-messaging)"
        )
    event = yaml.safe_load((directory / at_epoch[0]).read_text(encoding="utf-8"))
    if not isinstance(event, dict) or not isinstance(event.get("session_uuid"), str):
        raise InvalidArgument(f"the holder event for epoch {int(epoch)} of request {request_uuid} cannot be read")
    return Holder(int(epoch), event["session_uuid"])


def take_hold(
    log_root: Path,
    request_uuid: str,
    session_uuid: str,
    host_uuid: str,
    now: Callable[[], datetime.datetime],
    mint: Callable[[], str],
    commit: CommitRecords,
) -> Holder:
    """Make `session_uuid` the holder at the next epoch, committing the event; a session already holding keeps its epoch."""
    require_session_uuid(session_uuid)
    held = current_holder(log_root, request_uuid)
    if held is not None and held.session_uuid == session_uuid:
        return held
    epoch = (held.epoch if held else 0) + 1
    with exclusive_lock(_directory(log_root, request_uuid)):
        taken = current_holder(log_root, request_uuid)
        if taken is not None and taken.epoch >= epoch:
            raise NotTheHolder(f"another session took the hold of request {request_uuid} at epoch {epoch} first")
        event = {
            "holder_event_uuid": mint(),
            "request": request_uuid,
            "epoch": epoch,
            "session_uuid": session_uuid,
            "replaces_session_uuid": held.session_uuid if held else None,
            "host_uuid": host_uuid,
            "taken_at": now().astimezone(datetime.UTC).isoformat().replace("+00:00", "Z"),
        }
        path = _directory(log_root, request_uuid) / f"{epoch:06d}-{event['holder_event_uuid']}.yaml"
        create_atomically(path, yaml.safe_dump(event, sort_keys=False))
    commit([path], f"Request log: holder epoch {epoch} for request {request_uuid}")
    return Holder(epoch, session_uuid)


def require_holder(log_root: Path, request_uuid: str, session_uuid: str) -> Holder:
    """The hold, when `session_uuid` has it; refused when no session or another session holds the request."""
    held = current_holder(log_root, request_uuid)
    if held is None:
        raise NotTheHolder(f"no session holds request {request_uuid}; take the hold first")
    if held.session_uuid != session_uuid:
        raise NotTheHolder(
            f"request {request_uuid} is held by another session at epoch {held.epoch}; this session was replaced and acts on it no more"
        )
    return held
