"""Which steward sessions and request logs a harness session has used, kept on this machine only.

The request log names a steward session by its `session_uuid`, never by a harness's own session identifier
(`guideline:reception-and-the-request-log` § The Request Log). The stop guard and the compaction hooks are given only the
harness's identifier, so each `steward-threads` command, run in the harness's shell, binds the two here: in
`.steward-threads/sessions/` of the steward's checkout, which ignores itself in git, one file per harness session named
by a hash of its identifier, as the kernel's stop guard keeps its own state (`guideline:stop-guard` § What the Guard
Remembers). A binding also names where each request's log is on this machine, a path, which is why it stays here.

Effects: reads and writes files under the steward's checkout, and reads the harness's session variables.
"""

import hashlib
import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml
from convergence_engine_kernel.atomic_files import exclusive_lock, replace_atomically
from convergence_engine_kernel.errors import MalformedRecord
from convergence_engine_kernel.yaml_loading import YAMLError, load_yaml

STATE_DIRECTORY = ".steward-threads"
_SESSIONS = "sessions"
_SELF_IGNORE = "# Written by steward-threads; this machine's only, never committed.\n*\n"
# The variables a harness sets for its shell commands: Claude Code's, then OpenCode's (`pattern:steward-threads-commands`).
HARNESS_SESSION_VARIABLES = ("CLAUDE_CODE_SESSION_ID", "OPENCODE_SESSION_ID")


@dataclass(frozen=True, slots=True)
class BoundRequestLog:
    session_uuid: str  # the steward session that used it
    request_uuid: str  # stored under the key 'request', as the request log names it
    log_root: Path  # the request log on this machine, in the steward's worktree for the request


@dataclass(frozen=True, slots=True)
class SessionBinding:
    request_logs: tuple[BoundRequestLog, ...]
    compaction_refused: bool = False  # the last manual compaction was refused, so the next one goes ahead
    manual_compaction: str | None = None  # the member's own choice made in this session, applied before it merges


def harness_session_id(environment: Mapping[str, str] = os.environ) -> str | None:
    """The harness session this command runs in, when a harness set one."""
    return next((environment[name] for name in HARNESS_SESSION_VARIABLES if environment.get(name)), None)


def binding_path(root: Path, harness_session: str) -> Path:
    # A session ID is the harness's to choose; hashing it keeps any character out of the file name.
    return root / STATE_DIRECTORY / _SESSIONS / f"{hashlib.sha256(harness_session.encode('utf-8')).hexdigest()[:32]}.yaml"


def read_binding(root: Path, harness_session: str) -> SessionBinding:
    """The harness session's binding in this checkout; an empty one when it has none. One that cannot be read is
    raised, never taken as empty, so a session's threads are not let go unseen."""
    path = binding_path(root, harness_session)
    if not path.is_file():
        return SessionBinding(())
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
        logs = tuple(BoundRequestLog(entry["session_uuid"], entry["request"], Path(entry["log_root"])) for entry in raw["request_logs"])
        refused = raw.get("compaction_refused") is True
        chosen = raw.get("manual_compaction")
    except (YAMLError, KeyError, TypeError) as error:
        raise MalformedRecord(
            f"the session binding {path} cannot be read ({error}); delete it and run any steward-threads command"
        ) from error
    return SessionBinding(logs, refused, None if chosen is None else str(chosen))


def _write(root: Path, harness_session: str, binding: SessionBinding) -> None:
    ignore = root / STATE_DIRECTORY / ".gitignore"
    if not ignore.exists():
        replace_atomically(ignore, _SELF_IGNORE)
    document = {
        "request_logs": [
            {"session_uuid": bound.session_uuid, "request": bound.request_uuid, "log_root": str(bound.log_root)}
            for bound in binding.request_logs
        ],
        "compaction_refused": binding.compaction_refused,
        "manual_compaction": binding.manual_compaction,
    }
    replace_atomically(binding_path(root, harness_session), yaml.safe_dump(document, sort_keys=False))


def bind_request_log(root: Path, harness_session: str, bound: BoundRequestLog) -> None:
    """Add the request log the steward session used to the harness session's binding; nothing when it is there."""
    with exclusive_lock(root / STATE_DIRECTORY):
        binding = read_binding(root, harness_session)
        if bound in binding.request_logs:
            return
        _write(root, harness_session, SessionBinding((*binding.request_logs, bound), binding.compaction_refused, binding.manual_compaction))


def remember_compaction_refused(root: Path, harness_session: str, refused: bool) -> None:
    """Whether the harness session's last manual compaction was refused (`guideline:threads` § Before Compaction)."""
    with exclusive_lock(root / STATE_DIRECTORY):
        binding = read_binding(root, harness_session)
        _write(root, harness_session, SessionBinding(binding.request_logs, refused, binding.manual_compaction))


def remember_manual_compaction(root: Path, harness_session: str, value: str) -> None:
    """The member's own `manual_compaction`, chosen in this session: applied here at once, before the group workspace
    holds it on its default branch (`guideline:threads` § Before Compaction)."""
    with exclusive_lock(root / STATE_DIRECTORY):
        binding = read_binding(root, harness_session)
        _write(root, harness_session, SessionBinding(binding.request_logs, binding.compaction_refused, value))
