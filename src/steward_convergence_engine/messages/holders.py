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
from convergence_engine_kernel.messages.compose import IDENTIFIER

HOLDERS = "holders"
_EPOCH_NAME = re.compile(r"^(\d{6})\.yaml$")


def require_identifier(name: str, value: str) -> None:
    if not IDENTIFIER.match(value):
        raise InvalidArgument(f"the {name} `{value}` is not an identifier (a UUID or a slug)")


class NotTheHolder(KernelError):
    """The session acting on a request is not its holder: another session took the hold at a newer epoch."""


@dataclass(frozen=True)
class Holder:
    epoch: int
    session_id: str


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
    if not isinstance(event, dict) or not isinstance(event.get("session_id"), str):
        raise InvalidArgument(f"the holder event for epoch {epochs[-1]} of request {request} cannot be read")
    return Holder(epochs[-1], event["session_id"])


def take_hold(log_root: Path, request: str, session_id: str, now: Callable[[], datetime.datetime], mint: Callable[[], str]) -> Holder:
    """Make `session_id` the holder at the next epoch; a session already holding keeps its epoch."""
    if not session_id.strip():
        raise InvalidArgument("--session-id names the steward session taking the hold")
    held = current_holder(log_root, request)
    if held is not None and held.session_id == session_id:
        return held
    epoch = (held.epoch if held else 0) + 1
    event = {
        "holder_event_uuid": mint(),
        "request": request,
        "epoch": epoch,
        "session_id": session_id,
        "replaces_session_id": held.session_id if held else None,
        "taken_at": now().astimezone(datetime.UTC).isoformat().replace("+00:00", "Z"),
    }
    try:
        create_atomically(_directory(log_root, request) / f"{epoch:06d}.yaml", yaml.safe_dump(event, sort_keys=False))
    except FileExistsError:
        raise NotTheHolder(f"another session took the hold of request {request} at epoch {epoch} first") from None
    return Holder(epoch, session_id)


def require_holder(log_root: Path, request: str, session_id: str) -> Holder:
    """The hold, when `session_id` has it; refused when no session or another session holds the request."""
    held = current_holder(log_root, request)
    if held is None:
        raise NotTheHolder(f"no session holds request {request}; take the hold first")
    if held.session_id != session_id:
        raise NotTheHolder(
            f"request {request} is held by another session at epoch {held.epoch}; this session was replaced and acts on it no more"
        )
    return held
