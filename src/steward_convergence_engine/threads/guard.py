"""What a harness session's steward threads still owe: the stop guard's condition, and the compaction hooks.

The stop guard asks `noted_threads` through `.engine-stop-guard.yaml` (the kernel's `guideline:stop-guard`
§ Conditions): it reads local files only and owes one obligation per thread the session noted and has not yet recorded or
closed (`guideline:threads` § The Stop Guard). The compaction hooks read the same threads (§ Before Compaction).

Effects: reads the session's bindings and the request logs they name.
"""

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path

from convergence_engine_kernel.errors import MalformedRecord
from convergence_engine_kernel.stop_guard.conditions import worktree_roots
from convergence_engine_kernel.stop_guard.obligations import Obligation

from steward_convergence_engine.registries import read_steward_vocabulary
from steward_convergence_engine.routing.request_log import read_events
from steward_convergence_engine.threads.ledger import Thread, fold_threads, only_noted, open_threads
from steward_convergence_engine.threads.operations import DESTINATIONS_REGISTRY, threads_of_sessions
from steward_convergence_engine.threads.session_bindings import BoundRequestLog, read_binding

OPENED = "request-opened"
PARTICIPANTS = "participant_member_uuids"


@dataclass(frozen=True, slots=True)
class SessionThreads:
    session_uuids: tuple[str, ...]  # the steward sessions the harness session used, in the order first bound
    threads: tuple[Thread, ...]  # every thread those sessions noted
    member_uuid: str | None = None  # the one member taking part in every request it used; None when not exactly one


def bound_request_logs(root: Path, harness_session: str) -> list[BoundRequestLog]:
    """Every request log the harness session used, from its bindings in this checkout and each of its worktrees."""
    bound: list[BoundRequestLog] = []
    for tree in worktree_roots(root):
        bound += [entry for entry in read_binding(tree, harness_session).request_logs if entry not in bound]
    return bound


def session_threads(root: Path, harness_session: str) -> SessionThreads:
    """The threads the harness session's steward sessions noted. A bound request log that is gone is raised: the
    threads it held cannot be read, and are never taken as none."""
    bound = bound_request_logs(root, harness_session)
    session_uuids = tuple(dict.fromkeys(entry.session_uuid for entry in bound))
    threads: dict[str, Thread] = {}
    participants: set[str] = set()
    for request_uuid, log_root in dict.fromkeys((entry.request_uuid, entry.log_root) for entry in bound):
        if not log_root.is_dir():
            raise MalformedRecord(f"the request log of request {request_uuid} is no longer at {log_root}; its threads cannot be read")
        events = [event.fields for event in read_events(log_root, request_uuid)]
        threads |= fold_threads(events)
        participants |= {str(member) for event in events if event.get("event_kind") == OPENED for member in event.get(PARTICIPANTS) or ()}
    member_uuid = next(iter(participants)) if len(participants) == 1 else None
    return SessionThreads(session_uuids, tuple(threads_of_sessions(list(threads.values()), session_uuids)), member_uuid)


def record_command(thread: Thread, destinations: Collection[str]) -> str:
    """The command that records a noted thread, with what the session fills in. Pure."""
    return (
        f"`task threads -- --session-uuid {thread.noted_by_session_uuid} record"
        f" --request {thread.request_uuid} --thread {thread.thread_uuid}"
        f" --as <{'|'.join(sorted(destinations))}> --identifier <its slug, UUID or ask> [--repository <slug>]`"
    )


def close_command(thread: Thread) -> str:
    return (
        f"`task threads -- --session-uuid {thread.noted_by_session_uuid} close"
        f" --request {thread.request_uuid} --thread {thread.thread_uuid}"
        " --reason <why it goes no further>`"
    )


def thread_obligation(thread: Thread, destinations: Collection[str]) -> Obligation:
    """A thread only noted, owed until something that another session can resume from holds it. Pure."""
    return Obligation(
        obligation_key=f"thread:{thread.thread_uuid}",
        summary=f"thread {thread.thread_uuid} (request {thread.request_uuid}) is only noted: {thread.line} [context: {thread.context}]",
        next_action=f"record it with enough context for another session to resume it, then {record_command(thread, destinations)}; "
        f"or, if it goes no further, {close_command(thread)}",
        actionable=True,
    )


def noted_threads(root: Path, session_id: str) -> list[Obligation]:
    """The stop guard's condition: one obligation per thread the session noted and has neither recorded nor closed."""
    noted = only_noted(session_threads(root, session_id).threads)
    if not noted:
        return []
    destinations = read_steward_vocabulary(DESTINATIONS_REGISTRY)
    return [thread_obligation(thread, destinations) for thread in noted]


def threads_listing(threads: Sequence[Thread]) -> str:
    """The open threads, one per line, each with its state, request and context. Pure."""
    return "\n".join(
        f"- {thread.state}: {thread.line} (thread {thread.thread_uuid}, request {thread.request_uuid}; context: {thread.context})"
        for thread in open_threads(threads)
    )
