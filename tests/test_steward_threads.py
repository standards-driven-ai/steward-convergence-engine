"""steward-threads: the threads ledger, the stop guard's condition, the compaction hooks and the command line."""

import datetime
import io
import json
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Any

import pytest
import yaml
from convergence_engine_kernel.errors import InvalidArgument, KernelDataMissing, MalformedRecord
from convergence_engine_kernel.grants.workspaces import WORKSPACE_DIRECTORY_VARIABLE
from convergence_engine_kernel.machine_settings import mint_host_uuid
from convergence_engine_kernel.stop_guard.conditions import ask_every_condition

from steward_convergence_engine.configuration.preferences import COMPACT_WITHOUT_SAVING, REFUSE, SAVE_THEN_COMPACT
from steward_convergence_engine.registries import read_steward_vocabulary
from steward_convergence_engine.routing.group_workspace import RequestLogCheckout
from steward_convergence_engine.routing.operations import RoutingLog, open_request
from steward_convergence_engine.routing.request_log import event_kinds, read_events
from steward_convergence_engine.steward_root import STEWARD_ROOT
from steward_convergence_engine.threads import cli, guard
from steward_convergence_engine.threads.compaction import (
    after_compaction_context,
    opencode_compaction_instructions,
    pre_compact,
    steward_state,
)
from steward_convergence_engine.threads.guard import SessionThreads, noted_threads, session_threads, thread_obligation
from steward_convergence_engine.threads.ledger import (
    CLOSED,
    MERGED,
    NOTED,
    RECORDED,
    STATE_AFTER,
    Thread,
    fold_threads,
    open_threads_line,
)
from steward_convergence_engine.threads.operations import (
    DESTINATIONS_REGISTRY,
    RecordedAs,
    close_thread,
    merge_thread,
    note_thread,
    record_thread,
    request_threads,
)
from steward_convergence_engine.threads.session_bindings import (
    STATE_DIRECTORY,
    BoundRequestLog,
    bind_request_log,
    binding_path,
    harness_session_id,
    read_binding,
)

MEMBER = "4f1c2a9e-0000-4000-8000-000000000001"
SESSION = "4f1c2a9e-0000-4000-8000-0000000005e5"
OTHER_SESSION = "4f1c2a9e-0000-4000-8000-0000000005e6"
HOST = "4f1c2a9e-0000-4000-8000-0000000000a5"
REQUEST = "0190b8a0-0000-7000-8000-0000000000aa"
HARNESS = "harness-session-1"
NOW = datetime.datetime(2026, 12, 15, 9, 0, tzinfo=datetime.UTC)
COMMITS: list[tuple[list[Path], str]] = []
MEMBERS_ASKED_FOR: list[str | None] = []  # the members the hooks resolved a setting for


def minter() -> Callable[[], str]:
    counter: Iterator[int] = iter(range(1, 10_000))
    return lambda: f"0190b8a0-0000-7000-9000-{next(counter):012d}"


def record_commit(paths: Sequence[Path], message: str) -> None:
    COMMITS.append((list(paths), message))


@pytest.fixture(autouse=True)
def no_commits_carried_over() -> None:
    COMMITS.clear()
    MEMBERS_ASKED_FOR.clear()


@pytest.fixture(autouse=True)
def machine_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(WORKSPACE_DIRECTORY_VARIABLE, str(tmp_path / "configuration" / "workspaces.yaml"))


def logged(tmp_path: Path, session_uuid: str = SESSION, mint: Callable[[], str] | None = None) -> RoutingLog:
    return RoutingLog(tmp_path / "request-log", session_uuid, HOST, lambda: NOW, mint or minter(), record_commit)


@pytest.fixture
def log(tmp_path: Path) -> RoutingLog:
    opened = logged(tmp_path)
    open_request(opened, REQUEST, "Book a table online", [MEMBER], "the harness session")
    return opened


# The ledger


def noted(thread: str, session_uuid: str = SESSION) -> dict[str, str]:
    return {"event_kind": "thread-noted", "thread": thread, "request": REQUEST, "line": "l", "context": "c", "session_uuid": session_uuid}


def test_folding_moves_each_thread_to_its_latest_state_and_passes_over_other_events() -> None:
    events: list[dict[str, Any]] = [
        {"event_kind": "request-opened"},
        noted("t1"),
        noted("t2"),
        noted("t3"),
        {"event_kind": "thread-recorded", "thread": "t1", "recorded_as": {"destination": "request", "identifier": REQUEST}},
        {"event_kind": "thread-merged", "thread": "t1"},
        {"event_kind": "thread-recorded", "thread": "t2", "recorded_as": {"destination": "ask", "identifier": "a"}},
        {"event_kind": "thread-closed", "thread": "unknown"},
    ]
    threads = fold_threads(events)
    assert {name: thread.state for name, thread in threads.items()} == {"t1": MERGED, "t2": RECORDED, "t3": NOTED}
    assert threads["t2"].recorded_as == {"destination": "ask", "identifier": "a"}
    assert threads["t3"].recorded_as is None
    assert open_threads_line(threads.values()) == "Open threads: 2"
    assert open_threads_line([]) == "Open threads: 0"


def test_the_thread_kinds_and_states_are_the_registries() -> None:
    assert set(STATE_AFTER) <= event_kinds()
    assert set(STATE_AFTER.values()) == read_steward_vocabulary("thread-states")
    assert read_steward_vocabulary("thread-destinations") == {"backlog-item", "request", "ask"}


# Noting and moving threads


def test_noting_a_thread_writes_and_commits_its_event(log: RoutingLog) -> None:
    thread = note_thread(log, REQUEST, "  Group asks by the work  ", "the maintainer's third message")
    event = read_events(log.log_root, REQUEST)[-1].fields
    assert event["event_kind"] == "thread-noted"
    assert (event["thread"], event["line"], event["context"], event["session_uuid"]) == (
        thread,
        "Group asks by the work",
        "the maintainer's third message",
        SESSION,
    )
    assert COMMITS[-1][1] == f"Request log: thread-noted for request {REQUEST}"


@pytest.mark.parametrize(
    ("line", "context", "message"),
    [("", "c", "--line is empty"), ("two\nlines", "c", "--line is one line"), ("l", " ", "--context is empty")],
)
def test_an_incomplete_thread_is_refused_and_not_written(log: RoutingLog, line: str, context: str, message: str) -> None:
    with pytest.raises(InvalidArgument, match=message):
        note_thread(log, REQUEST, line, context)
    assert [event.event_kind for event in read_events(log.log_root, REQUEST)] == ["request-opened"]


def test_a_thread_needs_an_opened_request_and_a_steward_session(tmp_path: Path, log: RoutingLog) -> None:
    with pytest.raises(InvalidArgument, match="never opened"):
        note_thread(log, "0190b8a0-0000-7000-8000-0000000000bb", "l", "c")
    with pytest.raises(InvalidArgument, match="--session-uuid"):
        note_thread(logged(tmp_path, session_uuid=""), REQUEST, "l", "c")


@pytest.mark.parametrize(
    ("recorded_as", "fields"),
    [
        (RecordedAs("backlog-item", "group-by-the-work", "steward-convergence-engine"), {"repository": "steward-convergence-engine"}),
        (RecordedAs("request", "0190b8a0-0000-7000-8000-0000000000cc", None), {}),
        (RecordedAs("ask", "0190b8a0-0000-7000-8000-0000000000dd", None), {}),
    ],
)
def test_recording_names_what_holds_the_thread(log: RoutingLog, recorded_as: RecordedAs, fields: dict[str, str]) -> None:
    thread = note_thread(log, REQUEST, "l", "c")
    record_thread(log, REQUEST, thread, recorded_as)
    event = read_events(log.log_root, REQUEST)[-1].fields
    assert event["recorded_as"] == {"destination": recorded_as.destination, "identifier": recorded_as.identifier, **fields}
    assert request_threads(log, REQUEST)[0].state == RECORDED


@pytest.mark.parametrize(
    ("recorded_as", "message"),
    [
        (RecordedAs("issue", "x", None), "is not one of"),
        (RecordedAs("backlog-item", "Not A Slug", "steward"), "not a backlog item's slug"),
        (RecordedAs("backlog-item", "a-slug", None), "--repository names"),
        (RecordedAs("request", REQUEST, "steward"), "only for a backlog item"),
        (RecordedAs("request", "4f1c2a9e-0000-4000-8000-000000000001", None), "not a request's UUID"),
        (RecordedAs("ask", "not an identifier", None), "not an identifier"),
        (RecordedAs("ask", " ", None), "--identifier is empty"),
    ],
)
def test_a_record_that_does_not_name_its_holder_is_refused(log: RoutingLog, recorded_as: RecordedAs, message: str) -> None:
    thread = note_thread(log, REQUEST, "l", "c")
    with pytest.raises(InvalidArgument, match=message):
        record_thread(log, REQUEST, thread, recorded_as)
    assert request_threads(log, REQUEST)[0].state == NOTED


def test_a_thread_moves_only_forward(log: RoutingLog) -> None:
    first, second = note_thread(log, REQUEST, "one", "c"), note_thread(log, REQUEST, "two", "c")
    holder = RecordedAs("request", "0190b8a0-0000-7000-8000-0000000000cc", None)
    with pytest.raises(InvalidArgument, match="only a thread recorded can take thread-merged"):
        merge_thread(log, REQUEST, first, "PR 7")
    record_thread(log, REQUEST, first, holder)
    with pytest.raises(InvalidArgument, match="only a thread noted can take thread-recorded"):
        record_thread(log, REQUEST, first, holder)
    for merged_in, message in (("", "--merged-in is empty"), ("PR 7\nand more", "--merged-in is one line")):
        with pytest.raises(InvalidArgument, match=message):
            merge_thread(log, REQUEST, first, merged_in)
    merge_thread(log, REQUEST, first, "https://example.org/pull/7")
    with pytest.raises(InvalidArgument, match="is merged"):
        close_thread(log, REQUEST, first, "late")
    close_thread(log, REQUEST, second, "Already covered by the routing backlog")
    with pytest.raises(InvalidArgument, match="is closed"):
        close_thread(log, REQUEST, second, "again")
    with pytest.raises(InvalidArgument, match="has no thread"):
        close_thread(log, REQUEST, "0190b8a0-0000-7000-8000-0000000000ee", "r")
    with pytest.raises(InvalidArgument, match="--reason is empty"):
        close_thread(log, REQUEST, note_thread(log, REQUEST, "three", "c"), " ")
    assert [thread.state for thread in request_threads(log, REQUEST)] == [MERGED, CLOSED, NOTED]


def test_a_recorded_thread_may_be_closed(log: RoutingLog) -> None:
    thread = note_thread(log, REQUEST, "l", "c")
    record_thread(log, REQUEST, thread, RecordedAs("ask", "an-ask", None))
    close_thread(log, REQUEST, thread, "The ask was withdrawn")
    assert request_threads(log, REQUEST)[0].state == CLOSED


# Session bindings


def test_the_harness_session_is_claude_codes_then_opencodes() -> None:
    assert harness_session_id({"CLAUDE_CODE_SESSION_ID": "c", "OPENCODE_SESSION_ID": "o"}) == "c"
    assert harness_session_id({"CLAUDE_CODE_SESSION_ID": "", "OPENCODE_SESSION_ID": "o"}) == "o"
    assert harness_session_id({}) is None


def test_a_binding_is_kept_once_per_request_log_and_ignored_by_git(tmp_path: Path) -> None:
    bound = BoundRequestLog(SESSION, REQUEST, tmp_path / "log")
    bind_request_log(tmp_path, HARNESS, bound)
    bind_request_log(tmp_path, HARNESS, bound)
    bind_request_log(tmp_path, HARNESS, BoundRequestLog(OTHER_SESSION, REQUEST, tmp_path / "log"))
    assert read_binding(tmp_path, HARNESS).request_logs == (bound, BoundRequestLog(OTHER_SESSION, REQUEST, tmp_path / "log"))
    assert read_binding(tmp_path, "another harness session").request_logs == ()
    assert (tmp_path / STATE_DIRECTORY / ".gitignore").read_text(encoding="utf-8").endswith("*\n")
    assert HARNESS not in binding_path(tmp_path, HARNESS).name


def test_a_binding_that_cannot_be_read_is_raised_not_taken_as_empty(tmp_path: Path) -> None:
    path = binding_path(tmp_path, HARNESS)
    path.parent.mkdir(parents=True)
    path.write_text("request_logs: [{session_uuid: x}]\n", encoding="utf-8")
    with pytest.raises(MalformedRecord, match="cannot be read"):
        read_binding(tmp_path, HARNESS)


# The stop guard's condition


def bound_log(tmp_path: Path, log: RoutingLog, session_uuid: str = SESSION) -> None:
    bind_request_log(tmp_path / "steward", HARNESS, BoundRequestLog(session_uuid, REQUEST, log.log_root))


def test_the_guard_owes_each_thread_the_session_noted_and_has_not_recorded_or_closed(tmp_path: Path, log: RoutingLog) -> None:
    owed = note_thread(log, REQUEST, "Never lose an idea", "the first message")
    recorded = note_thread(log, REQUEST, "Recorded already", "c")
    record_thread(log, REQUEST, recorded, RecordedAs("ask", "an-ask", None))
    other = logged(tmp_path, OTHER_SESSION, mint=lambda: "0190b8a0-0000-7000-9000-00000000ffff")
    note_thread(other, REQUEST, "Another session's", "c")
    bound_log(tmp_path, log)
    [obligation] = noted_threads(tmp_path / "steward", HARNESS)
    assert obligation.obligation_key == f"thread:{owed}"
    assert "Never lose an idea" in obligation.summary and "the first message" in obligation.summary
    assert f"--session-uuid {SESSION} record --request {REQUEST} --thread {owed}" in obligation.next_action
    assert "close --request" in obligation.next_action
    assert noted_threads(tmp_path / "steward", "an unbound harness session") == []


def test_the_record_command_offers_every_destination_the_registry_lists(tmp_path: Path, log: RoutingLog) -> None:
    note_thread(log, REQUEST, "Never lose an idea", "c")
    bound_log(tmp_path, log)
    [obligation] = noted_threads(tmp_path / "steward", HARNESS)
    destinations = read_steward_vocabulary(DESTINATIONS_REGISTRY)
    assert f"--as <{'|'.join(sorted(destinations))}>" in obligation.next_action


def test_a_thread_obligation_names_the_destinations_it_is_given() -> None:
    thread = Thread("t1", REQUEST, "line", "where", NOTED, SESSION)
    assert "--as <ask|request>" in thread_obligation(thread, {"request", "ask"}).next_action
    assert "--as <backlog-item>" in thread_obligation(thread, {"backlog-item"}).next_action


def test_the_guard_raises_when_the_destinations_registry_is_missing(
    tmp_path: Path, log: RoutingLog, monkeypatch: pytest.MonkeyPatch
) -> None:
    note_thread(log, REQUEST, "Never lose an idea", "c")
    bound_log(tmp_path, log)
    monkeypatch.setattr(guard, "DESTINATIONS_REGISTRY", "no-such-registry")
    with pytest.raises(KernelDataMissing, match="no-such-registry"):
        noted_threads(tmp_path / "steward", HARNESS)


def test_the_guard_reads_no_registry_when_nothing_is_only_noted(tmp_path: Path, log: RoutingLog, monkeypatch: pytest.MonkeyPatch) -> None:
    bound_log(tmp_path, log)
    monkeypatch.setattr(guard, "DESTINATIONS_REGISTRY", "no-such-registry")
    assert noted_threads(tmp_path / "steward", HARNESS) == []


def test_the_guard_raises_when_a_bound_request_log_is_gone(tmp_path: Path) -> None:
    bind_request_log(tmp_path, HARNESS, BoundRequestLog(SESSION, REQUEST, tmp_path / "gone"))
    with pytest.raises(MalformedRecord, match="no longer at"):
        session_threads(tmp_path, HARNESS)


def test_the_kernels_stop_guard_asks_the_stewards_condition(tmp_path: Path, log: RoutingLog) -> None:
    note_thread(log, REQUEST, "Never lose an idea", "c")
    steward = tmp_path / "steward"
    bound_log(tmp_path, log)
    (steward / ".engine-stop-guard.yaml").write_text((STEWARD_ROOT / ".engine-stop-guard.yaml").read_text(encoding="utf-8"))
    outcomes = {outcome.condition_slug: outcome for outcome in ask_every_condition(steward, HARNESS)}
    assert outcomes["noted-threads"].error is None
    assert len(outcomes["noted-threads"].obligations) == 1


# The compaction hooks


def a_thread(name: str, state: str) -> Thread:
    return Thread(name, REQUEST, f"line {name}", "where", state, SESSION)


def test_by_default_a_manual_compaction_is_refused_once_offering_the_member_three_choices() -> None:
    found = SessionThreads((SESSION,), (a_thread("t1", NOTED), a_thread("t2", RECORDED)), MEMBER)
    refused = pre_compact(found, "manual", refused_last=False, manual_compaction=REFUSE)
    reason = json.loads(refused.stdout)["reason"]
    assert json.loads(refused.stdout)["decision"] == "block" and refused.compaction_refused
    assert "Save open items as threads, then compact" in reason and "Compact without saving" in reason
    assert "line t1" in reason and "line t2" not in reason
    again = pre_compact(found, "manual", refused_last=True, manual_compaction=REFUSE)
    assert not again.compaction_refused
    assert "Open threads: 2" in again.stdout and SESSION in again.stdout and "line t2" in again.stdout


def test_the_refusal_offers_to_turn_it_off_for_the_member_by_a_command_never_a_file() -> None:
    known = SessionThreads((SESSION,), (), MEMBER)
    reason = json.loads(pre_compact(known, "manual", refused_last=False, manual_compaction=REFUSE).stdout)["reason"]
    assert "This refusal can be turned off for the member. Offer it" in reason
    assert f"`{SAVE_THEN_COMPACT}`" in reason and f"`{COMPACT_WITHOUT_SAVING}`" in reason and f"`{REFUSE}`" in reason
    assert f"`task threads -- manual-compaction --set <choice> --member-uuid {MEMBER}`" in reason
    assert "group-configuration.yaml" not in reason
    unknown = SessionThreads((SESSION,), ())
    reason = json.loads(pre_compact(unknown, "manual", refused_last=False, manual_compaction=REFUSE).stdout)["reason"]
    assert "--member-uuid <the member's UUID>" in reason


def test_save_then_compact_refuses_once_to_save_open_items_without_asking() -> None:
    found = SessionThreads((SESSION,), (a_thread("t1", NOTED),), MEMBER)
    refused = pre_compact(found, "manual", refused_last=False, manual_compaction=SAVE_THEN_COMPACT)
    reason = json.loads(refused.stdout)["reason"]
    assert refused.compaction_refused and "save open items as threads, as the member chose" in reason
    assert "ask the member" not in reason and "line t1" in reason and f"--member-uuid {MEMBER}" in reason
    assert not pre_compact(found, "manual", refused_last=True, manual_compaction=SAVE_THEN_COMPACT).compaction_refused


def test_compact_without_saving_goes_ahead_at_once_with_summary_instructions() -> None:
    found = SessionThreads((SESSION,), (a_thread("t1", NOTED),))
    answer = pre_compact(found, "manual", refused_last=False, manual_compaction=COMPACT_WITHOUT_SAVING)
    assert not answer.compaction_refused and "not yet a thread" in answer.stdout and "turned off" not in answer.stdout


def test_a_manual_compaction_is_refused_even_with_no_thread_only_noted() -> None:
    """Open items may be ideas not yet noted at all, so the offer is made whatever the threads."""
    refused = pre_compact(SessionThreads((SESSION,), ()), "manual", refused_last=False, manual_compaction=REFUSE)
    assert refused.compaction_refused and "thread(s) only noted:" not in json.loads(refused.stdout)["reason"]


def test_an_automatic_compaction_is_never_refused_and_a_non_steward_session_is_left_alone() -> None:
    found = SessionThreads((SESSION,), (a_thread("t1", NOTED),))
    for choice in (REFUSE, SAVE_THEN_COMPACT):
        automatic = pre_compact(found, "auto", refused_last=False, manual_compaction=choice)
        assert not automatic.compaction_refused and "not yet a thread" in automatic.stdout
    assert pre_compact(SessionThreads((), ()), "manual", refused_last=False, manual_compaction=REFUSE).stdout == ""
    summary = pre_compact(SessionThreads((SESSION,), ()), "manual", refused_last=True, manual_compaction=REFUSE).stdout
    assert "Keep each open thread" not in summary


def test_after_compaction_the_session_is_told_its_steward_sessions_and_open_threads() -> None:
    answer = json.loads(after_compaction_context(SessionThreads((SESSION,), (a_thread("t1", NOTED), a_thread("t2", CLOSED)))))
    context = answer["hookSpecificOutput"]["additionalContext"]
    assert answer["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert SESSION in context and "Open threads: 1" in context and "line t1" in context and "line t2" not in context
    assert after_compaction_context(SessionThreads((), ())) == ""


def test_opencode_is_given_the_summary_instructions_and_its_steward_state_as_plain_text() -> None:
    found = SessionThreads((SESSION,), (a_thread("t1", NOTED), a_thread("t2", CLOSED)))
    instructions = opencode_compaction_instructions(found)
    assert instructions == pre_compact(found, "auto", refused_last=False, manual_compaction=REFUSE).stdout
    assert SESSION in instructions and "Open threads: 1" in instructions and "line t1" in instructions
    assert "line t2" not in instructions and "decision" not in instructions
    state = steward_state(found)
    assert state == json.loads(after_compaction_context(found))["hookSpecificOutput"]["additionalContext"]
    assert SESSION in state and "line t1" in state and "line t2" not in state
    assert opencode_compaction_instructions(SessionThreads((), ())) == "" and steward_state(SessionThreads((), ())) == ""


# The command line


@pytest.fixture
def command_line(tmp_path: Path, log: RoutingLog) -> Callable[..., int]:
    mint_host_uuid()
    checkout = RequestLogCheckout(log.log_root, record_commit)
    mint = minter()
    for _ in range(10):
        mint()  # past the identifiers the fixture's log already used

    def choice_of(chosen: str) -> Callable[[str | None], str]:
        def resolve(member_uuid: str | None) -> str:
            MEMBERS_ASKED_FOR.append(member_uuid)
            return chosen

        return resolve

    def run(*argv: str, environment: dict[str, str] | None = None, stdin: str = "", manual_compaction: str = REFUSE) -> int:
        return cli.main(
            list(argv),
            now=lambda: NOW,
            mint=mint,
            open_log=lambda request_uuid: checkout,
            root=tmp_path / "steward",
            environment={"CLAUDE_CODE_SESSION_ID": HARNESS} if environment is None else environment,
            stdin=io.StringIO(stdin),
            manual_compaction=choice_of(manual_compaction),
            commit=record_commit,
        )

    return run


def test_the_command_line_notes_records_counts_and_lists(command_line: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    common = ("--session-uuid", SESSION)
    assert command_line(*common, "note", "--request", REQUEST, "--line", "Group by the work", "--context", "message 3") == 0
    thread = capsys.readouterr().out.split()[2]
    assert command_line(*common, "count") == 0
    assert capsys.readouterr().out == "Open threads: 1\n"
    record = ("record", "--request", REQUEST, "--thread", thread, "--as", "backlog-item", "--identifier", "group-by-the-work")
    assert command_line(*common, *record) == cli.EXIT_REFUSED
    assert "--repository" in capsys.readouterr().err
    assert command_line(*common, *record, "--repository", "steward-convergence-engine") == 0
    assert command_line(*common, "merged", "--request", REQUEST, "--thread", thread, "--merged-in", "PR 9") == 0
    assert command_line(*common, "note", "--request", REQUEST, "--line", "Another", "--context", "message 4") == 0
    capsys.readouterr()
    assert command_line(*common, "list") == 0
    listed = capsys.readouterr().out
    assert listed.startswith("Open threads: 1\n") and "Another" in listed and "Group by the work" not in listed
    assert command_line("list", "--request", REQUEST, environment={}) == 0
    assert "Another" in capsys.readouterr().out
    closing = ("close", "--request", REQUEST, "--thread", thread, "--reason", "r")
    assert command_line(*common, *closing) == cli.EXIT_REFUSED
    assert "is merged" in capsys.readouterr().err


def test_without_a_harness_session_the_thread_is_written_with_a_warning_and_the_count_is_refused(
    command_line: Callable[..., int], capsys: pytest.CaptureFixture[str]
) -> None:
    assert command_line("--session-uuid", SESSION, "note", "--request", REQUEST, "--line", "l", "--context", "c", environment={}) == 0
    assert "the stop guard cannot hold this session" in capsys.readouterr().err
    assert command_line("count", environment={}) == cli.EXIT_REFUSED
    assert "CLAUDE_CODE_SESSION_ID" in capsys.readouterr().err


def test_the_hooks_answer_from_the_sessions_threads_and_a_failure_is_never_a_block(
    command_line: Callable[..., int], capsys: pytest.CaptureFixture[str]
) -> None:
    assert command_line("--session-uuid", SESSION, "note", "--request", REQUEST, "--line", "Keep me", "--context", "c") == 0
    capsys.readouterr()
    given = json.dumps({"session_id": HARNESS, "trigger": "manual"})
    assert command_line("hook", "claude-code-pre-compact", stdin=given) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "block"
    assert command_line("hook", "claude-code-pre-compact", stdin=given) == 0
    assert "Keep me" in capsys.readouterr().out
    assert command_line("hook", "claude-code-pre-compact", stdin=given) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "block"
    assert command_line("hook", "claude-code-pre-compact", stdin=given, manual_compaction=COMPACT_WITHOUT_SAVING) == 0
    assert "Keep me" in capsys.readouterr().out
    assert set(MEMBERS_ASKED_FOR) == {MEMBER}
    assert command_line("hook", "claude-code-session-start", stdin=json.dumps({"session_id": HARNESS, "source": "compact"})) == 0
    assert "Keep me" in json.loads(capsys.readouterr().out)["hookSpecificOutput"]["additionalContext"]
    opencode = json.dumps({"session_id": HARNESS})
    assert command_line("hook", "opencode-compaction", stdin=opencode) == 0
    answered = capsys.readouterr().out
    assert "Keep me" in answered and SESSION in answered
    assert command_line("hook", "opencode-compaction", stdin=json.dumps({"session_id": "unbound"})) == 0
    assert capsys.readouterr().out == ""
    assert command_line("hook", "opencode-context", stdin=opencode) == 0
    state = capsys.readouterr().out
    assert state.startswith("Steward state") and SESSION in state and "Keep me" in state
    assert command_line("hook", "opencode-compaction", stdin="{}") == cli.EXIT_HOOK_FAILED
    assert "opencode-compaction" in capsys.readouterr().err
    assert command_line("hook", "claude-code-pre-compact", stdin="not json") == cli.EXIT_HOOK_FAILED
    assert "claude-code-pre-compact" in capsys.readouterr().err


def test_a_member_turns_the_refusal_off_for_themselves_and_this_session_applies_it_at_once(
    command_line: Callable[..., int], capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    assert command_line("--session-uuid", SESSION, "note", "--request", REQUEST, "--line", "Keep me", "--context", "c") == 0
    COMMITS.clear()
    assert command_line("manual-compaction", "--set", COMPACT_WITHOUT_SAVING) == 0
    assert f"member {MEMBER}: {COMPACT_WITHOUT_SAVING}" in capsys.readouterr().out
    written = tmp_path / "group-configuration.yaml"
    assert yaml.safe_load(written.read_text(encoding="utf-8")) == {
        "members": {MEMBER: {"engines": {"steward": {"other": {"manual_compaction": COMPACT_WITHOUT_SAVING}}}}}
    }
    assert [paths for paths, _ in COMMITS] == [[written]]
    given = json.dumps({"session_id": HARNESS, "trigger": "manual"})
    assert command_line("hook", "claude-code-pre-compact", stdin=given, manual_compaction=REFUSE) == 0
    assert "Keep me" in capsys.readouterr().out  # the session's own choice wins before the file is merged


def test_setting_the_manual_compaction_refuses_a_value_off_its_list_and_a_session_with_no_request(
    command_line: Callable[..., int], capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    assert command_line("manual-compaction", "--set", "never", "--member-uuid", MEMBER) == cli.EXIT_REFUSED
    assert "no request open" in capsys.readouterr().err
    assert command_line("--session-uuid", SESSION, "note", "--request", REQUEST, "--line", "l", "--context", "c") == 0
    assert command_line("manual-compaction", "--set", "never") == cli.EXIT_REFUSED
    assert "not `never`" in capsys.readouterr().err
    assert not (tmp_path / "group-configuration.yaml").exists()
    assert command_line("manual-compaction", "--set", REFUSE, environment={}) == cli.EXIT_REFUSED
