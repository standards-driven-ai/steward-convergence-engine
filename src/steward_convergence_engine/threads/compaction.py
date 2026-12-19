"""What the compaction hooks say about a session's threads (`guideline:threads` § Before Compaction). Pure.

Claude Code runs a PreCompact hook before it summarizes a conversation: a `decision: block` refuses the compaction, and
otherwise the hook's stdout becomes instructions for the summary; a SessionStart hook with the `compact` matcher runs
after it, and its `additionalContext` is added to the session's context (Hooks reference, Anthropic,
https://code.claude.com/docs/en/hooks § PreCompact and § SessionStart, read 2026-12-15). Only a manual compaction is
ever refused, as the member's `other.manual_compaction` says: an automatic one can be Claude Code's recovery at the
context limit, where a refusal surfaces as an error. OpenCode cannot refuse one; its plugin adds the summary
instructions to the compaction, and the session's steward state to every model request.
"""

import json
from dataclasses import dataclass

from steward_convergence_engine.configuration.preferences import COMPACT_WITHOUT_SAVING, REFUSE, SAVE_THEN_COMPACT
from steward_convergence_engine.threads.guard import SessionThreads, threads_listing
from steward_convergence_engine.threads.ledger import only_noted, open_threads_line

MANUAL = "manual"
_SAVE_OPEN_ITEMS = (
    "note every ask or side idea not yet a thread (`task threads -- note`), and record (`task threads -- record`) "
    "or close (`task threads -- close`) each thread only noted"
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


def _member_option(found: SessionThreads) -> str:
    return f" --member-uuid {found.member_uuid}" if found.member_uuid else " --member-uuid <the member's UUID>"


def _offer_to_change(found: SessionThreads) -> str:
    """The friction disclosure: the member may change this for themselves, in the session, by a command run for them."""
    return (
        "This refusal can be turned off for the member. Offer it: the member may set their own choice to "
        f"`{SAVE_THEN_COMPACT}` (open items are saved as threads, then compaction goes ahead, without asking) or "
        f"`{COMPACT_WITHOUT_SAVING}` (compaction goes ahead at once), or keep `{REFUSE}` (this question each time). "
        f"With their answer, run `task threads -- manual-compaction --set <choice>{_member_option(found)}`: it applies "
        "to this session at once, and to the member's later sessions once this request's group-workspace pull request "
        "merges."
    )


def _noted_listing(found: SessionThreads) -> str:
    noted = only_noted(found.threads)
    return f"\n{len(noted)} thread(s) only noted:\n" + threads_listing(noted) if noted else ""


def _refusal(found: SessionThreads) -> str:
    reason = (
        "Before compacting, ask the member to choose one:\n"
        f"1. Save open items as threads, then compact: {_SAVE_OPEN_ITEMS}.\n"
        "2. Compact without saving: compact again now, and it goes ahead.\n"
        f"3. {_offer_to_change(found)}"
    )
    return json.dumps({"decision": "block", "reason": reason + _noted_listing(found)})


def _save_then_compact(found: SessionThreads) -> str:
    reason = (
        f"Before compacting, save open items as threads, as the member chose (`{SAVE_THEN_COMPACT}`): {_SAVE_OPEN_ITEMS}. "
        "Then compact again, and it goes ahead. To change this choice: "
        f"`task threads -- manual-compaction --set <{REFUSE}|{COMPACT_WITHOUT_SAVING}>{_member_option(found)}`."
    )
    return json.dumps({"decision": "block", "reason": reason + _noted_listing(found)})


def pre_compact(found: SessionThreads, trigger: str, refused_last: bool, manual_compaction: str) -> PreCompactAnswer:
    """For a manual compaction the last of which was not refused already: refuse it offering the member's choices
    (`refuse`), or refuse it to save open items first (`save-then-compact`). Otherwise, `compact-without-saving` or an
    automatic compaction, tell the summary what to keep. Nothing for a session that used no steward session."""
    if not found.session_uuids:
        return PreCompactAnswer("", False)
    if trigger == MANUAL and not refused_last:
        if manual_compaction == REFUSE:
            return PreCompactAnswer(_refusal(found), True)
        if manual_compaction == SAVE_THEN_COMPACT:
            return PreCompactAnswer(_save_then_compact(found), True)
    return PreCompactAnswer(_summary_instructions(found), False)


def opencode_compaction_instructions(found: SessionThreads) -> str:
    """What OpenCode's `compaction` hook adds to the summary request: the same instructions a Claude Code compaction
    that goes ahead gives, as plain text. OpenCode cannot refuse a compaction. Nothing for a session that used no
    steward session."""
    return _summary_instructions(found) if found.session_uuids else ""


def steward_state(found: SessionThreads) -> str:
    """The session's steward sessions and open threads, as context it is given back after a compaction (Claude Code)
    or with every model request (OpenCode). Nothing for a session that used no steward session."""
    if not found.session_uuids:
        return ""
    state = (
        f"Steward state (guideline:threads): this harness session acts as steward session(s) {', '.join(found.session_uuids)}, "
        f"passed as --session-uuid. {open_threads_line(found.threads)}. Note any ask or side idea not yet a thread "
        "(`task threads -- note`), and record or close each thread only noted before the session ends."
    )
    listing = threads_listing(found.threads)
    return state + ("\n" + listing if listing else "")


def after_compaction_context(found: SessionThreads) -> str:
    """The SessionStart hook's answer after a compaction: the session's steward state, as context."""
    state = steward_state(found)
    if not state:
        return ""
    return json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": state}})
