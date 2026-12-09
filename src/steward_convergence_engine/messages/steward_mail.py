"""The steward's use of the message queue for one request: the environment an engine session is started with, reading
and acknowledging engines' messages, sending its own with the holder epoch, and asking an engine back when its message
failed the framing check instead of routing it.

Everything that writes requires the session to hold the request (`holders`), so a replaced session writes nothing.
The queue's layout, its atomic writes and the message kinds are the kernel's (`convergence_engine_kernel.messages`).
"""

import datetime
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

import yaml
from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.front_matter import parse_front_matter, split_front_matter
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.messages.compose import FAILED, IDENTIFIER, PASSED, TO_ENGINE, TO_STEWARD
from convergence_engine_kernel.messages.kinds import ENGINE, STEWARD, message_kinds
from convergence_engine_kernel.messages.operations import ACTED_ON, QUEUE_VARIABLE, REJECTED, REQUEST_VARIABLE
from convergence_engine_kernel.messages.transport import (
    ACKNOWLEDGEMENTS,
    MESSAGES,
    SEQUENCE_DIGITS,
    DirectoryQueue,
    StoredMessage,
    StreamAddress,
)

from steward_convergence_engine.identifiers import require_ask_identifier, require_request_uuid
from steward_convergence_engine.messages.holders import require_holder
from steward_convergence_engine.record_commits import CommitRecords

QUEUE = "message-queue"


@cache
def kinds_sent_by(sender: str) -> frozenset[str]:
    """The kinds `registry:message-kinds` at the pinned kernel lists for one sender."""
    return frozenset(kind.kind for kind in message_kinds().values() if kind.is_sent_by(sender))


def engines_with_streams(queue: DirectoryQueue, request: str) -> list[str]:
    """The engines with a stream for the request. The kernel's transport has no listing of engines, so this reads its
    layout's first two levels, `{queue}/{request}/{engine}/`, and nothing below them."""
    require_request_uuid(request)
    directory = queue.root / request
    if not directory.is_dir():
        return []
    return sorted(path.name for path in directory.iterdir() if path.is_dir() and IDENTIFIER.match(path.name))


@dataclass(frozen=True)
class StewardSession:
    log_root: Path  # the request log in the group workspace
    request: str
    session_uuid: str
    now: Callable[[], datetime.datetime]
    mint: Callable[[], str]  # a time-ordered UUID
    commit: CommitRecords  # commits what the session writes to the request log

    @property
    def queue(self) -> DirectoryQueue:
        return DirectoryQueue(self.log_root / QUEUE)

    def commit_written(self, paths: list[Path], what: str) -> None:
        """Commit only the messages and acknowledgements the steward wrote, never an engine's own messages."""
        self.commit(paths, f"Request log: {what} for request {self.request}")

    def _stream_directory(self, stream: StreamAddress) -> Path:
        return self.queue.root / stream.request / stream.engine / stream.direction

    def message_path(self, stream: StreamAddress, stored: StoredMessage) -> Path:
        """Where the kernel's `DirectoryQueue` puts a message (`backlog:kernel-message-queue-paths-for-a-shared-request-log`)."""
        return self._stream_directory(stream) / MESSAGES / f"{stored.sequence:0{SEQUENCE_DIGITS}d}-{stored.message_uuid}.md"

    def acknowledgement_path(self, stream: StreamAddress, message_uuid: str) -> Path:
        """Where the kernel's `DirectoryQueue` puts an acknowledgement (`backlog:kernel-message-queue-paths-for-a-shared-request-log`)."""
        return self._stream_directory(stream) / ACKNOWLEDGEMENTS / f"{message_uuid}.yaml"


@dataclass(frozen=True)
class EngineMessage:
    engine: str
    stored: StoredMessage
    header: dict[str, Any]
    body: str

    @property
    def framing_failed(self) -> bool:
        return self.header.get("framing_check") == FAILED


@dataclass(frozen=True)
class EngineMail:
    routable: list[EngineMessage]  # passed the framing check: routed as framed
    ask_back: list[EngineMessage]  # framing_check: failed: asked back, never routed
    rejected: list[tuple[str, str, str]]  # (engine, message_uuid, why), each now acknowledged as rejected
    gaps: dict[str, int]  # engine -> its first missing sequence; later mail waits


def engine_session_environment(session: StewardSession) -> dict[str, str]:
    """What the steward sets for an engine session it starts, so `engine-signal` finds this request's queue."""
    require_request_uuid(session.request)
    return {QUEUE_VARIABLE: session.queue.root.resolve().as_uri(), REQUEST_VARIABLE: session.request}


def _utc(moment: datetime.datetime) -> str:
    return moment.astimezone(datetime.UTC).isoformat().replace("+00:00", "Z")


def _header_of(text: str) -> dict[str, Any]:
    split = split_front_matter(text)
    parsed = parse_front_matter(split.front_matter_text) if split.front_matter_text is not None else None
    return parsed.fields if parsed is not None and parsed.fields is not None else {}


def _read(stored: StoredMessage, session: StewardSession, engine: str) -> tuple[dict[str, Any], str] | str:
    split = split_front_matter(stored.text)
    parsed = parse_front_matter(split.front_matter_text) if split.front_matter_text is not None else None
    if parsed is None or parsed.fields is None:
        return "its header is missing or does not parse"
    header, body = parsed.fields, split.body.strip()
    expected: dict[str, object] = {
        "message_uuid": stored.message_uuid,
        "request": session.request,
        "engine": engine,
        "direction": TO_STEWARD,
        "sequence": stored.sequence,
    }
    wrong = [name for name, value in expected.items() if header.get(name) != value]
    if wrong:
        return f"its header does not match where it was found: {', '.join(wrong)}"
    if header.get("kind") not in kinds_sent_by(ENGINE):
        return f"`{header.get('kind')}` is not a kind an engine sends"
    if header.get("framing_check") not in (PASSED, FAILED):
        return "it carries no framing_check: passed or failed"
    if not body:
        return "its body is empty"
    return header, body


def _acknowledgement(session: StewardSession, message_uuid: str, outcome: str, note: str) -> str:
    fields = {
        "acknowledgement_uuid": session.mint(),
        "message_uuid": message_uuid,
        "outcome": outcome,
        "note": note,
        "acknowledged_at": _utc(session.now()),
        "holder_session_uuid": session.session_uuid,
    }
    return yaml.safe_dump(fields, sort_keys=False, allow_unicode=True)


def read_engine_mail(session: StewardSession) -> EngineMail:
    """Every engine's unread mail for the request, in each stream's order up to any gap; unreadable mail is rejected."""
    require_holder(session.log_root, session.request, session.session_uuid)
    mail = EngineMail([], [], [], {})
    rejection_acknowledgement_paths: list[Path] = []
    for engine in engines_with_streams(session.queue, session.request):
        stream = StreamAddress(session.request, engine, TO_STEWARD)
        messages = session.queue.messages(stream)
        acknowledged = session.queue.acknowledged(stream)
        present = {stored.sequence for stored in messages}
        gap = next((sequence for sequence in range(1, max(present, default=0) + 1) if sequence not in present), None)
        if gap is not None:
            mail.gaps[engine] = gap
        for stored in messages:
            if stored.message_uuid in acknowledged or (gap is not None and stored.sequence > gap):
                continue
            read = _read(stored, session, engine)
            if isinstance(read, str):
                session.queue.add_acknowledgement(
                    stream, stored.message_uuid, _acknowledgement(session, stored.message_uuid, REJECTED, read)
                )
                mail.rejected.append((engine, stored.message_uuid, read))
                rejection_acknowledgement_paths.append(session.acknowledgement_path(stream, stored.message_uuid))
                continue
            message = EngineMessage(engine, stored, *read)
            (mail.ask_back if message.framing_failed else mail.routable).append(message)
    if mail.rejected:
        session.commit_written(rejection_acknowledgement_paths, "engine messages rejected")
    return mail


def _find(session: StewardSession, engine: str, message_uuid: str) -> EngineMessage:
    stream = StreamAddress(session.request, engine, TO_STEWARD)
    for stored in session.queue.messages(stream):
        if stored.message_uuid == message_uuid:
            read = _read(stored, session, engine)
            if isinstance(read, str):
                raise InvalidArgument(f"the message {message_uuid} cannot be read: {read}")
            return EngineMessage(engine, stored, *read)
    raise InvalidArgument(f"{engine} sent no message {message_uuid} for request {session.request}")


def acknowledge(session: StewardSession, engine: str, message_uuid: str, outcome: str, note: str) -> None:
    """Record that an engine's message was acted on, or deferred with a reason. A message that failed the framing check
    is never acted on as framed: it is asked back (`ask_back`) or deferred."""
    require_holder(session.log_root, session.request, session.session_uuid)
    if not note.strip():
        raise InvalidArgument("say what was done with the message" if outcome == ACTED_ON else "--reason says why the message is deferred")
    message = _find(session, engine, message_uuid)
    if outcome == ACTED_ON and message.framing_failed:
        raise InvalidArgument(
            f"the message {message_uuid} failed the framing check, so it is not routed: ask the engine back with ask-back"
        )
    stream = StreamAddress(session.request, engine, TO_STEWARD)
    session.queue.add_acknowledgement(stream, message_uuid, _acknowledgement(session, message_uuid, outcome, note.strip()))
    session.commit_written([session.acknowledgement_path(stream, message_uuid)], f"{engine} message {message_uuid} {outcome}")


def send_to_engine(
    session: StewardSession, engine: str, kind: str, body: str, ask: str | None = None, reply_to: str | None = None
) -> StoredMessage:
    """Send one of the steward's kinds to an engine, carrying the request's holder epoch."""
    held = require_holder(session.log_root, session.request, session.session_uuid)
    if kind not in kinds_sent_by(STEWARD):
        raise InvalidArgument(f"`{kind}` is not a kind the steward sends ({', '.join(sorted(kinds_sent_by(STEWARD)))})")
    if not body.strip():
        raise InvalidArgument("the body is empty")
    if ask is not None:
        require_ask_identifier(ask)
    if reply_to is not None and uuid_version(reply_to) is None:
        raise InvalidArgument(f"reply_to `{reply_to}` is not a message's UUID")
    message_uuid = session.mint()

    def render(sequence: int) -> str:
        header: dict[str, Any] = {
            "message_uuid": message_uuid,
            "request": session.request,
            "ask": ask,
            "engine": engine,
            "direction": TO_ENGINE,
            "sequence": sequence,
            "kind": kind,
            "reply_to": reply_to,
            "holder_epoch": held.epoch,
            "authentication": "",
            "sent_at": _utc(session.now()),
        }
        present = {key: value for key, value in header.items() if value is not None}
        return f"---\n{yaml.safe_dump(present, sort_keys=False, allow_unicode=True)}---\n\n{body.strip()}\n"

    stream = StreamAddress(session.request, engine, TO_ENGINE)
    stored = session.queue.append_message(stream, message_uuid, render)
    session.commit_written([session.message_path(stream, stored)], f"{kind} {message_uuid} to {engine}")
    return stored


def ask_back(session: StewardSession, engine: str, message_uuid: str, question: str) -> str:
    """For a message that failed the framing check: reply with a `question` asking what it falls short on, instead of
    routing it, and acknowledge it. A repeat finds the reply already sent and sends no second one. Returns the reply's UUID."""
    require_holder(session.log_root, session.request, session.session_uuid)
    message = _find(session, engine, message_uuid)
    if not message.framing_failed:
        raise InvalidArgument(f"the message {message_uuid} passed the framing check; route it as framed")
    if not question.strip():
        raise InvalidArgument("--question says what the engine must restate before the message can be routed")
    replies = session.queue.messages(StreamAddress(session.request, engine, TO_ENGINE))
    existing = next((stored.message_uuid for stored in replies if _header_of(stored.text).get("reply_to") == message_uuid), None)
    reply_uuid = existing or send_to_engine(session, engine, "question", question, message.header.get("ask"), message_uuid).message_uuid
    stream = StreamAddress(session.request, engine, TO_STEWARD)
    if message_uuid not in session.queue.acknowledged(stream):
        note = f"not routed: framing_check failed; asked back in {reply_uuid}"
        session.queue.add_acknowledgement(stream, message_uuid, _acknowledgement(session, message_uuid, ACTED_ON, note))
        session.commit_written([session.acknowledgement_path(stream, message_uuid)], f"{engine} message {message_uuid} asked back")
    return reply_uuid
