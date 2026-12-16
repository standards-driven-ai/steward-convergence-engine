"""A request's threads, folded from its request-log events. Pure.

A thread is one ask or side idea that came up in a steward session, noted in one line with a pointer to its context so
it is never set down and lost (`guideline:threads`). It moves from `noted` to `recorded` (a backlog item, a request or
an ask holds it with the context to resume it), and on to `merged` or `closed`; its states: `registry:thread-states`.
Each move is an event of its own in the request where it was noted (`pattern:request-log-event` § Fields by Kind).
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from typing import Any

THREAD_NOTED = "thread-noted"
THREAD_RECORDED = "thread-recorded"
THREAD_MERGED = "thread-merged"
THREAD_CLOSED = "thread-closed"

NOTED = "noted"
RECORDED = "recorded"
MERGED = "merged"
CLOSED = "closed"

# The state each thread event moves a thread to, and the states it may move it from.
STATE_AFTER = {THREAD_NOTED: NOTED, THREAD_RECORDED: RECORDED, THREAD_MERGED: MERGED, THREAD_CLOSED: CLOSED}
MOVES_FROM = {THREAD_RECORDED: (NOTED,), THREAD_MERGED: (RECORDED,), THREAD_CLOSED: (NOTED, RECORDED)}
OPEN_STATES = (NOTED, RECORDED)


@dataclass(frozen=True, slots=True)
class Thread:
    # The event fields `thread` and `request`: event fields name a record bare, as `ask` does; code qualifies it.
    thread_uuid: str
    request_uuid: str
    line: str
    context: str
    state: str
    noted_by_session_uuid: str
    recorded_as: Mapping[str, str] | None = None


def fold_threads(events: Iterable[Mapping[str, Any]]) -> dict[str, Thread]:
    """Every thread the events note, in the state their latest move left it. Events of other kinds, and moves of a thread
    never noted, are passed over: the tools that write them refuse such a move, so none is expected."""
    threads: dict[str, Thread] = {}
    for fields in events:
        kind = fields.get("event_kind")
        if kind == THREAD_NOTED:
            threads[fields["thread"]] = Thread(
                fields["thread"], fields["request"], fields["line"], fields["context"], NOTED, fields["session_uuid"]
            )
        elif kind in MOVES_FROM and fields.get("thread") in threads:
            moved = replace(threads[fields["thread"]], state=STATE_AFTER[kind])
            if kind == THREAD_RECORDED:
                moved = replace(moved, recorded_as=fields["recorded_as"])
            threads[fields["thread"]] = moved
    return threads


def open_threads(threads: Iterable[Thread]) -> list[Thread]:
    """The threads still open: only noted, or recorded and not yet merged or closed."""
    return [thread for thread in threads if thread.state in OPEN_STATES]


def only_noted(threads: Iterable[Thread]) -> list[Thread]:
    return [thread for thread in threads if thread.state == NOTED]


def open_threads_line(threads: Iterable[Thread]) -> str:
    """The line a steward reply ends with (`guideline:threads` § The Open-Threads Count)."""
    still_open = open_threads(threads)
    noted = len(only_noted(still_open))
    return f"Open threads: {len(still_open)} ({noted} only noted)"
