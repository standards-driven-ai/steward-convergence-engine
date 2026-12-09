"""steward-route: the catalog it routes against, the group workspace it records in, and the routing events it writes."""

import datetime
import os
import subprocess
from collections.abc import Callable, Iterator, Sequence
from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.discovery.manifest import EngineManifest
from convergence_engine_kernel.engine_bounds import Bound
from convergence_engine_kernel.errors import InvalidArgument, MalformedRecord
from convergence_engine_kernel.grants.workspaces import WORKSPACE_DIRECTORY_VARIABLE
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.machine_settings import (
    MachineSettingMissing,
    machine_settings_file,
    read_machine_settings,
    set_group_workspace,
)
from convergence_engine_kernel.messages.operations import QUEUE_VARIABLE, REQUEST_VARIABLE

from steward_convergence_engine.messages.holders import NotTheHolder, take_hold
from steward_convergence_engine.routing import cli
from steward_convergence_engine.routing.catalog import RoutableEngine, engines_producing, routable_engines
from steward_convergence_engine.routing.engine_sessions import (
    SessionHostRefused,
    list_engine_sessions,
    run_in_session_host,
    start_engine_session,
    stop_engine_session,
)
from steward_convergence_engine.routing.group_workspace import (
    REQUEST_LOG_DIRECTORY,
    GroupWorkspaceInsideTheSteward,
    open_request_log,
    require_outside_the_steward,
)
from steward_convergence_engine.routing.operations import (
    Confirmation,
    NoEngineProducesKind,
    RoutingCorrection,
    RoutingDecision,
    RoutingLog,
    SecondClassification,
    correct_routing,
    open_request,
    record_routing,
)
from steward_convergence_engine.routing.request_log import (
    REQUEST_OPENED,
    ROUTING_CORRECTION,
    ROUTING_DECISION,
    RUN_STARTED,
    RUN_STOPPED,
    UNPRODUCED_KIND,
    add_event,
    event_kinds,
    read_events,
)
from steward_convergence_engine.steward_root import STEWARD_ROOT

WORKSPACE = "4f1c2a9e-0000-4000-8000-00000000beef"
OTHER_WORKSPACE = "4f1c2a9e-0000-4000-8000-00000000cafe"
MEMBER = "4f1c2a9e-0000-4000-8000-000000000001"
SESSION = "4f1c2a9e-0000-4000-8000-0000000005e5"
HOST = "4f1c2a9e-0000-4000-8000-0000000000a5"
COMMIT = "a" * 40
NOW = datetime.datetime(2026, 12, 9, 8, 0, tzinfo=datetime.UTC)


def minter() -> Callable[[], str]:
    counter: Iterator[int] = iter(range(1, 10_000))
    return lambda: f"0190b8a0-0000-7000-9000-{next(counter):012d}"


PRODUCT_BOUNDS = (Bound("no-system-design", "Does not design the technical system"), Bound("no-code", "Does not write code"))


def manifest(slug: str, repository: str, kinds: tuple[str, ...], bounds: tuple[Bound, ...] = ()) -> EngineManifest:
    uuid = {"software-product": "1", "software-design": "2", "software-implementation": "3", "second-design": "4"}[slug]
    return EngineManifest(
        repository, COMMIT, f"4f1c2a9e-0000-4000-8000-00000000000{uuid}", slug, slug.title(), "Purpose", "0.1.0", kinds, (), (), bounds
    )


@pytest.fixture
def catalog_cache(tmp_path: Path) -> Path:
    path = tmp_path / "catalogs.sqlite"
    conn = cache.open_cache(path)
    for found in (
        manifest("software-product", str(tmp_path / "product"), ("use-case",), PRODUCT_BOUNDS),
        manifest("software-design", str(tmp_path / "design"), ("technical-design",)),
        manifest("software-implementation", "https://example.org/implementation.git", ("merge-proposal",)),
    ):
        cache.store_direct_read(conn, found, NOW)
    conn.close()
    return path


@pytest.fixture
def engines(catalog_cache: Path) -> list[RoutableEngine]:
    return routable_engines(cache.open_cache(catalog_cache))


@pytest.fixture(autouse=True)
def git_outside_any_hook(monkeypatch: pytest.MonkeyPatch) -> None:
    """A git hook running these tests sets GIT_DIR, GIT_INDEX_FILE and the like, which would point every git call, the
    kernel's included, at this repository instead of the test's workspace."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.org")


@pytest.fixture(autouse=True)
def machine_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """This machine's workspace directory, and so the kernel's machine settings beside it, kept inside the test."""
    directory = tmp_path / "configuration" / "workspaces.yaml"
    monkeypatch.setenv(WORKSPACE_DIRECTORY_VARIABLE, str(directory))
    return directory


def workspace_checkout(root: Path, workspace_uuid: str) -> Path:
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    identity = {"workspace_uuid": workspace_uuid, "workspace_slug": "group-workspace", "workspace_name": "A group workspace"}
    (root / "workspace.yaml").write_text(yaml.safe_dump(identity, sort_keys=False), encoding="utf-8")
    (root / ".gitignore").write_text(".claude/worktrees/\n", encoding="utf-8")
    git(root, "add", "workspace.yaml", ".gitignore")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-q", "-m", "identity")
    return root


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True)


@pytest.fixture
def group_workspace(tmp_path: Path, machine_directory: Path) -> Path:
    root = workspace_checkout(tmp_path / "group-workspace", WORKSPACE)
    machine_directory.parent.mkdir(parents=True, exist_ok=True)
    listing = {"workspaces": [{"workspace_uuid": WORKSPACE, "path": str(root)}]}
    machine_directory.write_text("# This machine's workspaces.\n" + yaml.safe_dump(listing), encoding="utf-8")
    return root


COMMITS: list[tuple[list[Path], str]] = []


def record_commit(paths: Sequence[Path], message: str) -> None:
    COMMITS.append((list(paths), message))


@pytest.fixture(autouse=True)
def no_commits_carried_over() -> None:
    COMMITS.clear()


@pytest.fixture
def log(tmp_path: Path) -> RoutingLog:
    return RoutingLog(tmp_path / "request-log", SESSION, HOST, lambda: NOW, minter(), record_commit)


def decision(
    request: str,
    result_kind: str = "use-case",
    engine: str | None = "software-product",
    ask: str | None = None,
    second_classification: SecondClassification | None = None,
    confirmation: Confirmation | None = None,
) -> RoutingDecision:
    return RoutingDecision(
        request,
        ask,
        "Let people book a table online",
        "Diners can reserve a table without calling",
        result_kind,
        engine,
        "A new capability for diners: a use case first",
        confirmation,
        second_classification,
    )


# The catalog


def test_the_catalog_lists_each_engine_with_its_result_kinds(engines: list[RoutableEngine]) -> None:
    assert {engine.engine_slug: engine.produced_result_kinds for engine in engines} == {
        "software-design": ("technical-design",),
        "software-implementation": ("merge-proposal",),
        "software-product": ("use-case",),
    }


def test_the_catalog_lists_the_bounds_each_engine_states(engines: list[RoutableEngine]) -> None:
    assert {engine.engine_slug: engine.bounds for engine in engines} == {
        "software-design": (),
        "software-implementation": (),
        "software-product": PRODUCT_BOUNDS,
    }


def test_an_engine_with_no_result_kinds_or_bounds_is_listed_with_none(tmp_path: Path) -> None:
    conn = cache.open_cache(tmp_path / "c.sqlite")
    cache.store_direct_read(conn, manifest("software-product", "/product", ()), NOW)
    assert [(engine.produced_result_kinds, engine.bounds) for engine in routable_engines(conn)] == [((), ())]


def test_the_newest_source_gives_an_engines_kinds_and_bounds(tmp_path: Path) -> None:
    conn = cache.open_cache(tmp_path / "c.sqlite")
    cache.store_direct_read(conn, manifest("software-product", "/product", ("use-case",), PRODUCT_BOUNDS), NOW)
    later = NOW + datetime.timedelta(days=1)
    cache.store_direct_read(conn, manifest("software-product", "/product", ("use-case", "user-story"), PRODUCT_BOUNDS[:1]), later)
    [engine] = routable_engines(conn)
    assert (engine.produced_result_kinds, engine.bounds) == (("use-case", "user-story"), PRODUCT_BOUNDS[:1])


def test_engines_producing_finds_only_the_engines_listing_the_kind(engines: list[RoutableEngine], tmp_path: Path) -> None:
    assert [engine.engine_slug for engine in engines_producing(engines, "use-case")] == ["software-product"]
    assert [engine.engine_slug for engine in engines_producing(engines, "merge-proposal")] == ["software-implementation"]
    assert engines_producing(engines, "brochure") == []


def test_an_empty_cache_lists_nothing(tmp_path: Path) -> None:
    assert routable_engines(cache.open_cache(tmp_path / "empty.sqlite")) == []


# The group workspace


def test_a_requests_log_is_in_the_stewards_worktree_for_that_request(group_workspace: Path) -> None:
    set_group_workspace(WORKSPACE)
    for request in ("0190b8a0-0000-7000-9000-000000000001", "0190b8a0-0000-7000-9000-000000000002"):
        worktree = group_workspace.resolve() / ".claude" / "worktrees" / f"request-log-{request}"
        assert open_request_log(request).log_root == worktree / REQUEST_LOG_DIRECTORY
        assert git_output(worktree, "symbolic-ref", "--short", "HEAD").strip() == f"request-log/{request}"


@pytest.mark.parametrize("request_identifier", ["booking", "4f1c2a9e-0000-4000-8000-000000000001"])
def test_a_request_that_is_not_a_version_7_uuid_is_refused_before_its_log_is_opened(
    group_workspace: Path, log: RoutingLog, request_identifier: str
) -> None:
    request = request_identifier
    set_group_workspace(WORKSPACE)
    with pytest.raises(InvalidArgument, match="is not a request's UUID"):
        open_request_log(request)
    assert not (group_workspace / ".claude").exists()
    with pytest.raises(InvalidArgument, match="is not a request's UUID"):
        open_request(log, request, "Booking", [MEMBER], "here")
    assert COMMITS == []


def test_a_machine_naming_no_group_workspace_refuses_with_the_command_to_run(group_workspace: Path) -> None:
    with pytest.raises(MachineSettingMissing, match="engine-config machine set-group-workspace"):
        open_request_log("0190b8a0-0000-7000-9000-000000000001")


def test_the_environment_names_no_group_workspace(group_workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STEWARD_GROUP_WORKSPACE_UUID", WORKSPACE)
    with pytest.raises(MachineSettingMissing):
        open_request_log("0190b8a0-0000-7000-9000-000000000001")


@pytest.mark.parametrize("inside", [Path(), Path("request-log"), Path("..")])
def test_a_group_workspace_that_is_or_holds_the_stewards_repository_is_refused(tmp_path: Path, inside: Path) -> None:
    steward = tmp_path / "steward"
    (steward / "request-log").mkdir(parents=True)
    with pytest.raises(GroupWorkspaceInsideTheSteward, match="the steward writes nothing there"):
        require_outside_the_steward(steward / inside, steward)
    with pytest.raises(GroupWorkspaceInsideTheSteward):
        require_outside_the_steward(STEWARD_ROOT / inside)


def test_a_group_workspace_beside_the_steward_is_its_own(tmp_path: Path) -> None:
    (tmp_path / "steward").mkdir()
    (tmp_path / "steward-workspace").mkdir()
    assert require_outside_the_steward(tmp_path / "steward-workspace", tmp_path / "steward") == (tmp_path / "steward-workspace").resolve()


# Opening a request and recording routing


def test_opening_a_request_writes_its_first_event(log: RoutingLog) -> None:
    request = open_request(log, log.mint(), "Online table booking", [MEMBER], "the harness session")
    [event] = read_events(log.log_root, request)
    assert event.fields["intent_summary"] == "Online table booking"
    assert event.fields["participant_member_uuids"] == [MEMBER]
    assert event.fields["event_kind"] == REQUEST_OPENED
    assert (event.fields["session_uuid"], event.fields["host_uuid"]) == (SESSION, HOST)
    assert event.fields["occurred_at"] == "2026-12-09T08:00:00Z"
    assert list(event.fields)[-3:] == ["session_uuid", "host_uuid", "occurred_at"]
    assert [
        ([log.log_root / "events" / request / f"{event.fields['event_uuid']}.yaml"], f"Request log: request-opened for request {request}")
    ] == COMMITS


@pytest.mark.parametrize(
    ("summary", "participants", "conversation", "message"),
    [
        (" ", [MEMBER], "here", "--summary"),
        ("Booking", [], "here", "participant"),
        ("Booking", ["someone"], "here", "member_uuid"),
        ("Booking", ["0190b8a0-0000-7000-9000-000000000001"], "here", "version 4"),
        ("Booking", [MEMBER], "", "--conversation"),
    ],
)
def test_an_incomplete_request_is_refused(log: RoutingLog, summary: str, participants: list[str], conversation: str, message: str) -> None:
    with pytest.raises(InvalidArgument, match=message):
        open_request(log, log.mint(), summary, participants, conversation)


def test_a_routing_decision_records_the_ask_a_given_confirmation_and_the_engines_producing_its_kind(
    log: RoutingLog, engines: list[RoutableEngine]
) -> None:
    request = open_request(log, log.mint(), "Online table booking", [MEMBER], "here")
    second = SecondClassification("technical-design", "closed-question service")
    confirmed = Confirmation(MEMBER, "Yes, that's it")
    recorded = record_routing(log, engines, decision(request, second_classification=second, confirmation=confirmed))
    fields = read_events(log.log_root, request)[-1].fields
    assert fields["event_kind"] == ROUTING_DECISION
    assert fields["ask"] == recorded.ask
    assert fields["asked_in_members_words"] == "Let people book a table online"
    assert fields["restated_intent"] == "Diners can reserve a table without calling"
    assert fields["confirmation"] == {"confirmed_by_member_uuid": MEMBER, "in_members_words": "Yes, that's it"}
    assert (fields["classified_result_kind"], fields["engine"]) == ("use-case", "software-product")
    assert fields["engines_producing_kind"] == ["software-product"]
    assert fields["second_classification"] == {"result_kind": "technical-design", "classifier": "closed-question service", "agrees": False}


def test_routing_a_different_kind_records_a_different_engine(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    record_routing(log, engines, decision(request, "technical-design", "software-design", ask="booking-design"))
    fields = read_events(log.log_root, request)[-1].fields
    assert (fields["ask"], fields["engine"], fields["engines_producing_kind"]) == ("booking-design", "software-design", ["software-design"])
    assert "second_classification" not in fields
    assert "confirmation" not in fields  # routing never waits for one


@pytest.mark.parametrize("engine", ["software-product", None])
def test_a_kind_no_engine_produces_is_recorded_as_unproduced_and_goes_to_the_member(
    log: RoutingLog, engines: list[RoutableEngine], engine: str | None
) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    second = SecondClassification("brochure", "closed-question service")
    with pytest.raises(NoEngineProducesKind, match=r"recorded as unproduced .*bring the ask to the member"):
        record_routing(log, engines, decision(request, "brochure", engine, ask="booking-brochure", second_classification=second))
    _opened, unproduced = read_events(log.log_root, request)
    assert unproduced.fields["event_kind"] == UNPRODUCED_KIND
    assert (unproduced.fields["ask"], unproduced.fields["classified_result_kind"]) == ("booking-brochure", "brochure")
    assert unproduced.fields["restated_intent"] == "Diners can reserve a table without calling"
    assert unproduced.fields["second_classification"]["agrees"] is True
    assert "engine" not in unproduced.fields and "engines_producing_kind" not in unproduced.fields
    assert unproduced.fields["session_uuid"] == SESSION
    assert [message for _, message in COMMITS][-1] == f"Request log: unproduced-kind for request {request}"


def test_an_unproduced_ask_that_is_incomplete_is_refused_and_not_recorded(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    with pytest.raises(InvalidArgument, match="--reason"):
        record_routing(log, engines, replace(decision(request, "brochure"), reason=" "))
    assert len(read_events(log.log_root, request)) == 1


def test_a_produced_kind_needs_the_engine_chosen(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    with pytest.raises(InvalidArgument, match="--engine names the engine"):
        record_routing(log, engines, decision(request, "use-case", None))
    assert len(read_events(log.log_root, request)) == 1


def test_an_engine_that_does_not_produce_the_kind_is_refused(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    with pytest.raises(InvalidArgument, match="does not produce `use-case`; the engines that do: software-product"):
        record_routing(log, engines, decision(request, "use-case", "software-design"))


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda routed: replace(routed, confirmation=Confirmation(MEMBER, "  ")), "--confirmation"),
        (lambda routed: replace(routed, confirmation=Confirmation("the member", "Yes")), "--confirmed-by"),
        (lambda routed: replace(routed, confirmation=Confirmation("0190b8a0-0000-7000-9000-000000000001", "Yes")), "version 4"),
        (lambda routed: replace(routed, restated_intent=""), "--restated"),
        (lambda routed: replace(routed, asked_in_members_words=""), "--asked"),
        (lambda routed: replace(routed, reason=""), "--reason"),
        (lambda routed: replace(routed, ask="Not An Identifier"), "ask"),
    ],
)
def test_an_incomplete_decision_is_refused(
    log: RoutingLog, engines: list[RoutableEngine], change: Callable[[RoutingDecision], RoutingDecision], message: str
) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    with pytest.raises(InvalidArgument, match=message):
        record_routing(log, engines, change(decision(request)))
    assert len(read_events(log.log_root, request)) == 1


def test_routing_needs_an_opened_request_and_a_session(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    with pytest.raises(InvalidArgument, match="never opened"):
        record_routing(log, engines, decision("0190b8a0-0000-7000-9000-000000009999"))
    for session_uuid in (" ", "harness-session-7f3a", "0190b8a0-0000-7000-9000-000000000001"):
        unminted = RoutingLog(log.log_root, session_uuid, HOST, log.now, log.mint, record_commit)
        with pytest.raises(InvalidArgument, match="--session-uuid"):
            open_request(unminted, log.mint(), "Booking", [MEMBER], "here")
    assert COMMITS == []


# Corrections


def test_a_correction_records_the_misroute_against_the_decision(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    recorded = record_routing(log, engines, decision(request))
    correction = RoutingCorrection(
        request, recorded.event_uuid, "technical-design", "software-design", "It is already specified", MEMBER, None
    )
    correct_routing(log, engines, correction)
    fields = read_events(log.log_root, request)[-1].fields
    assert fields["event_kind"] == ROUTING_CORRECTION
    assert fields["ask"] == recorded.ask
    assert fields["was"] == {"result_kind": "use-case", "engine": "software-product"}
    assert fields["corrected_to"] == {"result_kind": "technical-design", "engine": "software-design"}
    assert fields["corrected_by_member_uuid"] == MEMBER


def test_a_correction_of_an_unknown_decision_or_to_the_same_route_is_refused(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    recorded = record_routing(log, engines, decision(request))
    unknown = RoutingCorrection(request, "0190b8a0-0000-7000-9000-000000009999", "technical-design", "software-design", "why", MEMBER, None)
    with pytest.raises(InvalidArgument, match="no routing decision"):
        correct_routing(log, engines, unknown)
    same = RoutingCorrection(request, recorded.event_uuid, "use-case", "software-product", "why", MEMBER, None)
    with pytest.raises(InvalidArgument, match="nothing is corrected"):
        correct_routing(log, engines, same)
    nowhere = RoutingCorrection(request, recorded.event_uuid, "brochure", "software-product", "why", MEMBER, None)
    with pytest.raises(NoEngineProducesKind):
        correct_routing(log, engines, nowhere)


def test_a_correction_may_name_the_bound_of_the_engine_first_routed_to_that_the_route_crossed(
    log: RoutingLog, engines: list[RoutableEngine]
) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    recorded = record_routing(log, engines, decision(request))
    to_design = RoutingCorrection(request, recorded.event_uuid, "technical-design", "software-design", "A design ask", MEMBER, None)
    for bound, message in (("no-such-bound", "its bounds: no-system-design, no-code"), ("No Code", "states no bound")):
        with pytest.raises(InvalidArgument, match=message):
            correct_routing(log, engines, replace(to_design, bound_crossed=bound))
    assert len(read_events(log.log_root, request)) == 2
    correct_routing(log, engines, replace(to_design, bound_crossed="no-system-design"))
    assert read_events(log.log_root, request)[-1].fields["bound_crossed"] == "no-system-design"
    correct_routing(log, engines, to_design)
    assert "bound_crossed" not in read_events(log.log_root, request)[-1].fields


def test_a_bound_is_named_only_for_an_engine_still_in_the_catalog(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    recorded = record_routing(log, engines, decision(request))
    without_product = [engine for engine in engines if engine.engine_slug != "software-product"]
    correction = RoutingCorrection(request, recorded.event_uuid, "technical-design", "software-design", "why", MEMBER, "no-code")
    with pytest.raises(InvalidArgument, match="`software-product` is not in this machine's engine catalog"):
        correct_routing(log, without_product, correction)


# The request log


def test_the_event_kinds_are_the_registrys() -> None:
    assert event_kinds() == {REQUEST_OPENED, ROUTING_DECISION, ROUTING_CORRECTION, UNPRODUCED_KIND, RUN_STARTED, RUN_STOPPED}


def test_an_event_of_a_kind_outside_the_registry_is_refused(log: RoutingLog) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    with pytest.raises(InvalidArgument, match="registry:request-log-event-kinds"):
        add_event(log.log_root, request, {"event_uuid": "0190b8a0-0000-7000-9000-000000000002", "event_kind": "routed"})
    directory = log.log_root / "events" / request
    directory.mkdir(parents=True)
    (directory / "0190b8a0-0000-7000-9000-000000000003.yaml").write_text(
        "event_uuid: 0190b8a0-0000-7000-9000-000000000003\nevent_kind: routed\n", encoding="utf-8"
    )
    with pytest.raises(MalformedRecord, match="registry:request-log-event-kinds"):
        read_events(log.log_root, request)


def test_an_event_is_written_once_and_needs_a_time_ordered_identifier(log: RoutingLog) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    add_event(log.log_root, request, {"event_uuid": "0190b8a0-0000-7000-9000-000000000002", "event_kind": "request-opened"})
    with pytest.raises(FileExistsError):
        add_event(log.log_root, request, {"event_uuid": "0190b8a0-0000-7000-9000-000000000002", "event_kind": "request-opened"})
    with pytest.raises(InvalidArgument, match="time-ordered"):
        add_event(log.log_root, request, {"event_uuid": MEMBER, "event_kind": "request-opened"})


@pytest.mark.parametrize(("text", "message"), [("- a list\n", "is not an event"), ("event_uuid: [unclosed\n", "does not parse")])
def test_an_unreadable_event_is_refused_not_skipped(log: RoutingLog, text: str, message: str) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    directory = log.log_root / "events" / request
    directory.mkdir(parents=True)
    (directory / "0190b8a0-0000-7000-9000-000000000002.yaml").write_text(text, encoding="utf-8")
    with pytest.raises(MalformedRecord, match=message):
        read_events(log.log_root, request)


def test_the_command_line_refuses_a_malformed_event(catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]) -> None:
    set_group_workspace(WORKSPACE)
    request = "0190b8a0-0000-7000-9000-000000000001"
    directory = open_request_log(request).log_root / "events" / request
    directory.mkdir(parents=True)
    (directory / "0190b8a0-0000-7000-9000-000000000002.yaml").write_text("event_uuid: [unclosed\n", encoding="utf-8")
    record = ["--cache", str(catalog_cache), "--session-uuid", SESSION, "record", "--request", request, "--asked", "a", "--restated", "b"]
    assert run([*record, "--result-kind", "use-case", "--engine", "software-product", "--reason", "r"]) == cli.EXIT_REFUSED
    assert "does not parse" in capsys.readouterr().err


# Starting the engine's session


def held_request(log: RoutingLog) -> str:
    """A request opened and held by the log's session."""
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    take_hold(log.log_root, request, log.session_uuid, HOST, log.now, log.mint, record_commit)
    return request


def test_only_the_session_holding_the_request_starts_or_stops_its_engine_sessions(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, log.mint(), "Booking", [MEMBER], "here")
    host = SessionHost()
    with pytest.raises(NotTheHolder, match="take the hold"):
        start_engine_session(log, engines, request, "software-product", "claude-code", host)
    take_hold(log.log_root, request, SESSION, HOST, log.now, log.mint, record_commit)
    start_engine_session(log, engines, request, "software-product", "claude-code", host)
    successor = "4f1c2a9e-0000-4000-8000-0000000005e6"
    take_hold(log.log_root, request, successor, HOST, log.now, log.mint, record_commit)
    for act in (
        lambda: start_engine_session(log, engines, request, "software-design", "claude-code", host),
        lambda: stop_engine_session(log, request, "software-product", "Rerouted", host),
    ):
        with pytest.raises(NotTheHolder, match="epoch 2"):
            act()
    assert [command[1] for command in host.commands] == ["new-session"]
    assert read_events(log.log_root, request)[-1].fields["event_kind"] == RUN_STARTED


class SessionHost:
    """Stands in for the session host: records each command, prints what it is given, and refuses when told to."""

    def __init__(self, refusal: str | None = None, printed: str = "") -> None:
        self.commands: list[list[str]] = []
        self.refusal = refusal
        self.printed = printed

    def __call__(self, command: Sequence[str]) -> str:
        if self.refusal is not None:
            raise SessionHostRefused(self.refusal)
        self.commands.append(list(command))
        return self.printed


def test_starting_runs_the_engine_in_its_checkout_with_the_requests_queue_and_records_the_run(
    log: RoutingLog, engines: list[RoutableEngine]
) -> None:
    request = held_request(log)
    host = SessionHost()
    started = start_engine_session(log, engines, request, "software-product", "claude-code", host)
    [command] = host.commands
    product = next(engine for engine in engines if engine.engine_slug == "software-product")
    session_name = f"software-product-{request[-12:]}"
    assert command[:7] == ["tmux", "new-session", "-d", "-s", session_name, "-c", product.repository]
    assert f"{REQUEST_VARIABLE}={request}" in command and any(part.startswith(f"{QUEUE_VARIABLE}=") for part in command)
    assert command[-3:] == ["claude", "--permission-mode", "auto"]
    assert started.attach_command == f"tmux attach -t {session_name}"
    run = read_events(log.log_root, request)[-1].fields
    assert (run["event_uuid"], run["event_kind"], run["engine"], run["harness"]) == (
        started.event_uuid,
        RUN_STARTED,
        "software-product",
        "claude-code",
    )
    assert run["harness_command"] == ["claude", "--permission-mode", "auto"] and run["session_host"] == "tmux"
    start_engine_session(log, engines, request, "software-design", "opencode", host)
    assert host.commands[-1][-1] == "opencode"


def test_starting_refuses_an_unknown_or_remote_engine_a_harness_or_an_unopened_request(
    log: RoutingLog, engines: list[RoutableEngine]
) -> None:
    request = held_request(log)
    host = SessionHost()
    with pytest.raises(InvalidArgument, match="not in this machine's engine catalog"):
        start_engine_session(log, engines, request, "writing", "claude-code", host)
    with pytest.raises(InvalidArgument, match="not a local checkout"):
        start_engine_session(log, engines, request, "software-implementation", "claude-code", host)
    with pytest.raises(InvalidArgument, match="harness"):
        start_engine_session(log, engines, request, "software-product", "notepad", host)
    with pytest.raises(InvalidArgument, match="never opened"):
        start_engine_session(log, engines, "0190b8a0-0000-7000-9000-000000009999", "software-product", "claude-code", host)
    assert host.commands == []
    assert len(read_events(log.log_root, request)) == 1


def test_a_session_the_host_refuses_is_raised_and_no_run_is_recorded(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = held_request(log)
    with pytest.raises(SessionHostRefused, match="duplicate session"):
        start_engine_session(log, engines, request, "software-product", "claude-code", SessionHost("duplicate session"))
    assert len(read_events(log.log_root, request)) == 1


def test_a_requests_sessions_are_listed_by_name_with_how_to_attach() -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    printed = (
        "software-product-000000000001\t1\nsoftware-design-000000000001\t0\nsoftware-product-000000000002\t0\nan-unrelated-session\t0\n"
    )
    host = SessionHost(printed=printed)
    hosted = list_engine_sessions(request, host)
    assert [(session.engine, session.attached) for session in hosted] == [("software-product", True), ("software-design", False)]
    assert hosted[0].attach_command == "tmux attach -t software-product-000000000001"
    assert host.commands == [["tmux", "list-sessions", "-F", "#{session_name}\t#{session_attached}"]]


def test_no_running_host_lists_no_sessions_and_another_refusal_is_raised() -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    assert list_engine_sessions(request, SessionHost("tmux refused: no server running on /tmp/tmux-501/default")) == []
    with pytest.raises(SessionHostRefused, match="permission denied"):
        list_engine_sessions(request, SessionHost("tmux refused: permission denied"))


def test_stopping_kills_the_engines_session_and_records_why(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = held_request(log)
    host = SessionHost()
    start_engine_session(log, engines, request, "software-product", "claude-code", host)
    event_uuid = stop_engine_session(log, request, "software-product", "Rerouted to design", host)
    assert host.commands[-1] == ["tmux", "kill-session", "-t", f"software-product-{request[-12:]}"]
    stopped = read_events(log.log_root, request)[-1].fields
    assert (stopped["event_uuid"], stopped["event_kind"], stopped["engine"], stopped["reason"]) == (
        event_uuid,
        RUN_STOPPED,
        "software-product",
        "Rerouted to design",
    )


def test_stopping_needs_a_run_of_that_engine_and_a_reason(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = held_request(log)
    host = SessionHost()
    with pytest.raises(InvalidArgument, match="no run of `software-product`"):
        stop_engine_session(log, request, "software-product", "why", host)
    start_engine_session(log, engines, request, "software-product", "claude-code", host)
    with pytest.raises(InvalidArgument, match="--reason"):
        stop_engine_session(log, request, "software-product", " ", host)
    with pytest.raises(InvalidArgument, match="no run of `software-design`"):
        stop_engine_session(log, request, "software-design", "why", host)
    assert [command[1] for command in host.commands] == ["new-session"]
    with pytest.raises(SessionHostRefused, match="can't find session"):
        stop_engine_session(log, request, "software-product", "why", SessionHost("tmux refused: can't find session"))
    assert read_events(log.log_root, request)[-1].fields["event_kind"] == RUN_STARTED


def test_the_session_host_runner_returns_what_the_host_printed_and_raises_what_it_said() -> None:
    assert run_in_session_host(["echo", "one"]) == "one\n"
    with pytest.raises(SessionHostRefused, match="sh refused: no such session"):
        run_in_session_host(["sh", "-c", "echo no such session >&2; exit 1"])


# The command line


SHARED_MINT = minter()
SESSION_HOST = SessionHost()


def run(argv: list[str]) -> int:
    return cli.main(argv, lambda: NOW, SHARED_MINT, run_command=SESSION_HOST)


def git_output(root: Path, *arguments: str) -> str:
    return subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True, text=True).stdout


def opened(catalog_cache: Path, capsys: pytest.CaptureFixture[str]) -> tuple[str, list[str]]:
    """Open a request through the command line; returns it and the flags later commands take, with the minted session."""
    assert run(["--cache", str(catalog_cache), "open", "--summary", "Booking", "--participant", MEMBER, "--conversation", "here"]) == 0
    printed = capsys.readouterr().out
    request = printed.split()[2]
    session_uuid = printed.split("session ")[1].split(":")[0]
    return request, ["--cache", str(catalog_cache), "--session-uuid", session_uuid]


def test_open_mints_the_session_uuid_and_later_commands_take_it(
    catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    set_group_workspace(WORKSPACE)
    request, common = opened(catalog_cache, capsys)
    session_uuid = common[-1]
    assert uuid_version(session_uuid) == 4
    [event] = read_events(open_request_log(request).log_root, request)
    assert event.fields["session_uuid"] == session_uuid
    given = ["--cache", str(catalog_cache), "--session-uuid", SESSION, "open", "--summary", "B", "--participant", MEMBER]
    assert run([*given, "--conversation", "here"]) == 0
    assert f"session {SESSION}:" in capsys.readouterr().out
    record = ["record", "--request", request, "--asked", "a", "--restated", "b", "--result-kind", "use-case"]
    record += ["--engine", "software-product", "--reason", "r"]
    assert run(["--cache", str(catalog_cache), *record]) == cli.EXIT_REFUSED
    assert "--session-uuid" in capsys.readouterr().err


def test_the_command_line_opens_records_corrects_and_starts_committing_each_event(
    catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    set_group_workspace(WORKSPACE)
    main_before = git_output(group_workspace, "rev-parse", "main")
    assert run(["--cache", str(catalog_cache), "catalog"]) == 0
    listed = capsys.readouterr().out
    assert "software-product: use-case" in listed and "  will not: Does not write code (no-code)" in listed
    request, common = opened(catalog_cache, capsys)
    record = [*common, "record", "--request", request, "--asked", "Book a table", "--restated", "Reserve a table"]
    record += ["--engine", "software-product", "--reason", "A new capability"]
    assert run([*record, "--result-kind", "use-case"]) == 0
    routed = capsys.readouterr().out
    assert "to software-product" in routed and "report it to the member" in routed
    decision_uuid = routed.split("decision ")[1].split()[0]
    correct = [*common, "correct", "--request", request, "--decision", decision_uuid, "--result-kind", "technical-design"]
    correct += ["--engine", "software-design", "--reason", "Specified", "--corrected-by", MEMBER]
    assert run([*correct, "--bound-crossed", "no-such-bound"]) == cli.EXIT_REFUSED
    assert "states no bound `no-such-bound` (its bounds: no-system-design, no-code)" in capsys.readouterr().err
    assert run([*correct, "--bound-crossed", "no-system-design"]) == 0
    assert run([*common, "start", "--request", request, "--engine", "software-design"]) == cli.EXIT_REFUSED
    assert "take the hold" in capsys.readouterr().err
    request_log = open_request_log(request)
    host = read_machine_settings().host_uuid or ""
    take_hold(request_log.log_root, request, common[-1], host, lambda: NOW, SHARED_MINT, request_log.commit)
    events = read_events(request_log.log_root, request)
    assert events[-1].fields["bound_crossed"] == "no-system-design"
    assert events[-1].fields["host_uuid"] == read_machine_settings().host_uuid
    assert run([*common, "start", "--request", request, "--engine", "software-design"]) == 0
    started = capsys.readouterr().out
    assert f"attach: tmux attach -t software-design-{request[-12:]}" in started
    assert SESSION_HOST.commands[-1][:3] == ["tmux", "new-session", "-d"]
    SESSION_HOST.printed = f"software-design-{request[-12:]}\t0\n"
    assert run(["sessions", "--request", request]) == 0
    assert f"software-design: software-design-{request[-12:]} (detached)" in capsys.readouterr().out
    assert run([*common, "stop", "--request", request, "--engine", "software-design", "--reason", "Done"]) == 0
    assert f"stopped software-design for request {request}" in capsys.readouterr().out
    assert len(list((request_log.log_root / "events" / request).iterdir())) == 5
    side_branch = f"request-log/{request}"
    assert int(git_output(group_workspace, "rev-list", "--count", f"main..{side_branch}")) == 6  # five events and the hold
    assert git_output(group_workspace, "log", "-1", "--format=%s", side_branch).strip() == f"Request log: run-stopped for request {request}"
    assert git_output(group_workspace, "rev-parse", "main") == main_before
    assert git_output(group_workspace, "status", "--porcelain") == ""
    assert git_output(request_log.log_root, "status", "--porcelain") == ""
    SESSION_HOST.printed = ""
    assert run(["sessions", "--request", request]) == 0
    assert "no engine session is running" in capsys.readouterr().out


def test_the_command_line_exits_three_for_a_kind_no_engine_produces_and_two_when_refused(
    catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    set_group_workspace(WORKSPACE)
    request, common = opened(catalog_cache, capsys)
    record = [*common, "record", "--request", request, "--asked", "a", "--restated", "b", "--reason", "r"]
    assert run([*record, "--result-kind", "brochure"]) == cli.EXIT_NO_ENGINE
    assert "no catalogued engine produces `brochure`: recorded as unproduced" in capsys.readouterr().err
    assert read_events(open_request_log(request).log_root, request)[-1].fields["event_kind"] == UNPRODUCED_KIND
    assert git_output(group_workspace, "status", "--porcelain") == ""
    record += ["--engine", "software-product"]
    assert run([*record, "--result-kind", "use-case", "--second-kind", "use-case"]) == cli.EXIT_REFUSED
    assert run([*record, "--result-kind", "use-case", "--confirmed-by", MEMBER]) == cli.EXIT_REFUSED
    assert "--confirmed-by and --confirmation together" in capsys.readouterr().err
    assert run([*record, "--result-kind", "use-case", "--confirmed-by", MEMBER, "--confirmation", "Yes"]) == 0
    machine_settings_file().unlink()
    assert run([*common, "open", "--summary", "B", "--participant", MEMBER, "--conversation", "here"]) == cli.EXIT_REFUSED
    assert "engine-config machine set-group-workspace" in capsys.readouterr().err


def test_an_event_that_cannot_be_committed_is_refused_loudly_and_kept(
    catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    set_group_workspace(WORKSPACE)
    request, common = opened(catalog_cache, capsys)
    request_log = open_request_log(request)
    worktree_git_directory = Path(git_output(request_log.log_root.parent, "rev-parse", "--absolute-git-dir").strip())
    (worktree_git_directory / "index.lock").write_text("", encoding="utf-8")
    record = [*common, "record", "--request", request, "--asked", "a", "--restated", "b", "--reason", "r"]
    assert run([*record, "--result-kind", "use-case", "--engine", "software-product"]) == cli.EXIT_REFUSED
    assert "written but not committed" in capsys.readouterr().err
    assert len(read_events(request_log.log_root, request)) == 2


def test_the_catalog_says_so_when_nothing_is_catalogued(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(["--cache", str(tmp_path / "empty.sqlite"), "catalog"]) == 0
    assert "no engine is catalogued" in capsys.readouterr().out
