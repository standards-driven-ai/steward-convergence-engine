"""Which steward session holds a request, and the request's holder epoch.

Each change of holder is an event in the request log, added and never edited: `{log}/holders/{request}/{epoch, six
digits}.yaml`. Taking the hold writes the next epoch's file, which only one writer can create, so on one machine exactly
one session wins each epoch. The newest file names the holder.
"""

import datetime
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml
from convergence_engine_kernel.atomic_files import create_atomically
from convergence_engine_kernel.errors import InvalidArgument, KernelError

from steward_convergence_engine.identifiers import require_identifier, require_session_uuid
from steward_convergence_engine.record_commits import CommitRecords

HOLDERS = "holders"
_EPOCH_NAME = re.compile(r"^(\d{6})\.yaml$")


class NotTheHolder(KernelError):
    """The session acting on a request is not its holder: another session took the hold at a newer epoch."""


@dataclass(frozen=True)
class Holder:
    epoch: int
    session_uuid: str


def _directory(log_root: Path, request: str) -> Path:
    require_identifier("request", request)
    return log_root / HOLDERS / request


def current_holder(log_root: Path, request: str) -> Holder | None:
    directory = _directory(log_root, request)
    epochs = (
        sorted(int(found.group(1)) for path in directory.iterdir() if (found := _EPOCH_NAME.match(path.name))) if directory.is_dir() else []
    )
    if not epochs:
        return None
    event = yaml.safe_load((directory / f"{epochs[-1]:06d}.yaml").read_text(encoding="utf-8"))
    if not isinstance(event, dict) or not isinstance(event.get("session_uuid"), str):
        raise InvalidArgument(f"the holder event for epoch {epochs[-1]} of request {request} cannot be read")
    return Holder(epochs[-1], event["session_uuid"])


def take_hold(
    log_root: Path,
    request: str,
    session_uuid: str,
    host_uuid: str,
    now: Callable[[], datetime.datetime],
    mint: Callable[[], str],
    commit: CommitRecords,
) -> Holder:
    """Make `session_uuid` the holder at the next epoch, committing the event; a session already holding keeps its epoch."""
    require_session_uuid(session_uuid)
    held = current_holder(log_root, request)
    if held is not None and held.session_uuid == session_uuid:
        return held
    epoch = (held.epoch if held else 0) + 1
    event = {
        "holder_event_uuid": mint(),
        "request": request,
        "epoch": epoch,
        "session_uuid": session_uuid,
        "replaces_session_uuid": held.session_uuid if held else None,
        "host_uuid": host_uuid,
        "taken_at": now().astimezone(datetime.UTC).isoformat().replace("+00:00", "Z"),
    }
    try:
        path = _directory(log_root, request) / f"{epoch:06d}.yaml"
        create_atomically(path, yaml.safe_dump(event, sort_keys=False))
    except FileExistsError:
        raise NotTheHolder(f"another session took the hold of request {request} at epoch {epoch} first") from None
    commit([path], f"Request log: holder epoch {epoch} for request {request}")
    return Holder(epoch, session_uuid)


def require_holder(log_root: Path, request: str, session_uuid: str) -> Holder:
    """The hold, when `session_uuid` has it; refused when no session or another session holds the request."""
    held = current_holder(log_root, request)
    if held is None:
        raise NotTheHolder(f"no session holds request {request}; take the hold first")
    if held.session_uuid != session_uuid:
        raise NotTheHolder(
            f"request {request} is held by another session at epoch {held.epoch}; this session was replaced and acts on it no more"
        )
    return held
