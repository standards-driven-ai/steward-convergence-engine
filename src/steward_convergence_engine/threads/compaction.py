"""What the compaction hooks say about a session's threads (`guideline:threads` § Before Compaction). Pure.

Claude Code runs a PreCompact hook before it summarizes a conversation: a `decision: block` refuses the compaction, and
otherwise the hook's stdout becomes instructions for the summary; a SessionStart hook with the `compact` matcher runs
after it, and its `additionalContext` is added to the session's context (code.claude.com/docs/en/hooks § PreCompact,
§ SessionStart, read 2026-12-15). Only a manual compaction is ever refused: an automatic one runs because the context is
full, and refusing it would trap the session.
"""

import json
from dataclasses import dataclass

from steward_convergence_engine.threads.guard import SessionThreads, threads_fingerprint, threads_listing
from steward_convergence_engine.threads.ledger import only_noted, open_threads_line

MANUAL = "manual"


@dataclass(frozen=True, slots=True)
class PreCompactAnswer:
    stdout: str  # what the hook prints: a block, instructions for the summary, or nothing
    blocked_fingerprint: str | None  # the noted threads a refusal was given over, to remember; None when not refused


def _summary_instructions(found: SessionThreads) -> str:
    sessions = ", ".join(found.session_uuids)
    listing = threads_listing(found.threads)
    lines = [
        "Steward threads (guideline:threads): in the summary, keep every ask or side idea raised in this conversation that "
        "is not yet a thread, in the member's own words, with where it came up, so it can be noted after compaction "
        "with `task threads -- note`.",
        f"Keep the steward session UUIDs, passed as --session-uuid: {sessions}.",
        f"{open_threads_line(found.threads)}.",
    ]
    if listing:
        lines += ["Keep each open thread with its identifiers and context:", listing]
    return "\n".join(lines)


def pre_compact(found: SessionThreads, trigger: str, last_blocked_fingerprint: str | None) -> PreCompactAnswer:
    """Refuse a manual compaction once over the threads only noted, so they are recorded while their context is whole;
    otherwise tell the summary what to keep. Nothing for a session that used no steward session."""
    if not found.session_uuids:
        return PreCompactAnswer("", None)
    noted = only_noted(found.threads)
    fingerprint = threads_fingerprint(found.threads)
    if noted and trigger == MANUAL and fingerprint != last_blocked_fingerprint:
        reason = (
            f"{len(noted)} steward thread(s) are only noted; record each with the context another session needs to resume it "
            "(`task threads -- record`), or close it (`task threads -- close`), before compacting. Compacting again without "
            "a change goes ahead.\n" + threads_listing(noted)
        )
        return PreCompactAnswer(json.dumps({"decision": "block", "reason": reason}), fingerprint)
    return PreCompactAnswer(_summary_instructions(found), None)


def after_compaction_context(found: SessionThreads) -> str:
    """The SessionStart hook's answer after a compaction: the session's steward sessions and open threads, as context."""
    if not found.session_uuids:
        return ""
    context = (
        f"After compaction: this harness session acted as steward session(s) {', '.join(found.session_uuids)}. "
        f"{open_threads_line(found.threads)}. Note any ask or side idea the summary kept that is not yet a thread "
        "(`task threads -- note`), and record or close each thread only noted before the session ends (guideline:threads)."
    )
    listing = threads_listing(found.threads)
    if listing:
        context += "\n" + listing
    return json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}})
