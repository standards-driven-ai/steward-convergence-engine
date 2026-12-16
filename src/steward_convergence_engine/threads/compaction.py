"""What the compaction hooks say about a session's threads (`guideline:threads` § Before Compaction). Pure.

Claude Code runs a PreCompact hook before it summarizes a conversation: a `decision: block` refuses the compaction, and
otherwise the hook's stdout becomes instructions for the summary; a SessionStart hook with the `compact` matcher runs
after it, and its `additionalContext` is added to the session's context (Hooks reference, Anthropic,
https://code.claude.com/docs/en/hooks § PreCompact and § SessionStart, read 2026-12-15). Only a manual compaction is
ever refused, and only when the group's `other.manual_compaction_offers_saving_threads` is on: an automatic one can be
Claude Code's recovery at the context limit, where a refusal surfaces as an error.
"""

import json
from dataclasses import dataclass

from convergence_engine_kernel.group_configuration.options import GROUP_CONFIGURATION_FILE

from steward_convergence_engine.configuration.preferences import MANUAL_COMPACTION_OFFERS_SAVING_THREADS
from steward_convergence_engine.threads.guard import SessionThreads, threads_listing
from steward_convergence_engine.threads.ledger import only_noted, open_threads_line

MANUAL = "manual"
TURNING_THE_REFUSAL_OFF = (
    f"This refusal can be turned off for the group: in `{GROUP_CONFIGURATION_FILE}` at the root of the group workspace, "
    f"merged on its default branch, set `{MANUAL_COMPACTION_OFFERS_SAVING_THREADS}` to `false`. Its values: `true`, the "
    "default, refuses each manual compaction once, offering the two choices above; `false` never refuses, so each manual "
    "compaction goes ahead at once without saving, the summary still told what to keep."
)


@dataclass(frozen=True, slots=True)
class PreCompactAnswer:
    stdout: str  # what the hook prints: a refusal, instructions for the summary, or nothing
    compaction_refused: bool  # to remember, so the next manual compaction goes ahead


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


def _refusal(found: SessionThreads) -> str:
    noted = only_noted(found.threads)
    reason = (
        "Before compacting, choose one:\n"
        "1. Save open items as threads, then compact: note every ask or side idea not yet a thread (`task threads -- note`), "
        "and record (`task threads -- record`) or close (`task threads -- close`) each thread only noted.\n"
        "2. Compact without saving: compact again now, and it goes ahead."
    )
    if noted:
        reason += f"\n{len(noted)} thread(s) only noted:\n" + threads_listing(noted)
    reason += "\n" + TURNING_THE_REFUSAL_OFF
    return json.dumps({"decision": "block", "reason": reason})


def pre_compact(found: SessionThreads, trigger: str, refused_last: bool, offers_saving: bool) -> PreCompactAnswer:
    """Refuse a manual compaction, offering to save open items as threads first or to compact without saving, when the
    group's option is on and the last manual compaction was not refused already; otherwise tell the summary what to keep.
    Nothing for a session that used no steward session."""
    if not found.session_uuids:
        return PreCompactAnswer("", False)
    if trigger == MANUAL and offers_saving and not refused_last:
        return PreCompactAnswer(_refusal(found), True)
    return PreCompactAnswer(_summary_instructions(found), False)


def opencode_compaction_instructions(found: SessionThreads) -> str:
    """What OpenCode's `compaction` hook adds to the summary request: the same instructions a Claude Code compaction
    that goes ahead gives, as plain text. OpenCode cannot refuse a compaction. Nothing for a session that used no
    steward session."""
    return _summary_instructions(found) if found.session_uuids else ""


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
