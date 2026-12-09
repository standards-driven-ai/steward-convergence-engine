"""steward-route: the catalog it routes against, the group workspace it records in, and the routing events it writes."""

import datetime
import os
import subprocess
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.discovery.manifest import EngineManifest
from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.grants.workspaces import WORKSPACE_DIRECTORY_VARIABLE
from convergence_engine_kernel.messages.operations import QUEUE_VARIABLE, REQUEST_VARIABLE

from steward_convergence_engine.routing import cli
from steward_convergence_engine.routing.catalog import RoutableEngine, engines_producing, routable_engines
from steward_convergence_engine.routing.group_workspace import (
    GROUP_WORKSPACE_VARIABLE,
    REQUEST_LOG_DIRECTORY,
    GroupWorkspaceUnnamed,
    named_group_workspace_uuid,
    request_log_root,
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
    start_hint,
)
from steward_convergence_engine.routing.request_log import ROUTING_CORRECTION, ROUTING_DECISION, add_event, read_events

WORKSPACE = "4f1c2a9e-0000-4000-8000-00000000beef"
OTHER_WORKSPACE = "4f1c2a9e-0000-4000-8000-00000000cafe"
MEMBER = "4f1c2a9e-0000-4000-8000-000000000001"
COMMIT = "a" * 40
NOW = datetime.datetime(2026, 12, 9, 8, 0, tzinfo=datetime.UTC)


def minter() -> Callable[[], str]:
    counter: Iterator[int] = iter(range(1, 10_000))
    return lambda: f"0190b8a0-0000-7000-9000-{next(counter):012d}"


def manifest(slug: str, repository: str, kinds: tuple[str, ...]) -> EngineManifest:
    uuid = {"software-product": "1", "software-design": "2", "software-implementation": "3", "second-design": "4"}[slug]
    return EngineManifest(
        repository, COMMIT, f"4f1c2a9e-0000-4000-8000-00000000000{uuid}", slug, slug.title(), "Purpose", "0.1.0", kinds, (), ()
    )


@pytest.fixture
def catalog_cache(tmp_path: Path) -> Path:
    path = tmp_path / "catalogs.sqlite"
    conn = cache.open_cache(path)
    for found in (
        manifest("software-product", str(tmp_path / "product"), ("use-case",)),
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


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True)


@pytest.fixture
def group_workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "group-workspace"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    identity = {"workspace_uuid": WORKSPACE, "workspace_slug": "group-workspace", "workspace_name": "A group workspace"}
    (root / "workspace.yaml").write_text(yaml.safe_dump(identity, sort_keys=False), encoding="utf-8")
    git(root, "add", "workspace.yaml")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-q", "-m", "identity")
    directory = tmp_path / "workspaces.yaml"
    directory.write_text(yaml.safe_dump({"workspaces": [{"workspace_uuid": WORKSPACE, "path": str(root)}]}), encoding="utf-8")
    monkeypatch.setenv(WORKSPACE_DIRECTORY_VARIABLE, str(directory))
    return root


@pytest.fixture
def steward_root(tmp_path: Path) -> Path:
    root = tmp_path / "steward"
    root.mkdir()
    return root


@pytest.fixture
def log(tmp_path: Path) -> RoutingLog:
    return RoutingLog(tmp_path / "request-log", "steward-session-1", lambda: NOW, minter())


def decision(
    request: str,
    result_kind: str = "use-case",
    engine: str = "software-product",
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


def test_an_engine_with_no_result_kinds_is_listed_with_none(tmp_path: Path) -> None:
    conn = cache.open_cache(tmp_path / "c.sqlite")
    cache.store_direct_read(conn, manifest("software-product", "/product", ()), NOW)
    assert [engine.produced_result_kinds for engine in routable_engines(conn)] == [()]


def test_engines_producing_finds_only_the_engines_listing_the_kind(engines: list[RoutableEngine], tmp_path: Path) -> None:
    assert [engine.engine_slug for engine in engines_producing(engines, "use-case")] == ["software-product"]
    assert [engine.engine_slug for engine in engines_producing(engines, "merge-proposal")] == ["software-implementation"]
    assert engines_producing(engines, "brochure") == []


def test_an_empty_cache_lists_nothing(tmp_path: Path) -> None:
    assert routable_engines(cache.open_cache(tmp_path / "empty.sqlite")) == []


# The group workspace


def test_the_group_workspace_is_named_by_the_environment_when_lint_names_none(steward_root: Path) -> None:
    assert named_group_workspace_uuid(steward_root, {GROUP_WORKSPACE_VARIABLE: WORKSPACE}) == WORKSPACE


def test_the_steward_checkouts_lint_configuration_names_it_first(steward_root: Path) -> None:
    (steward_root / ".engine-lint.yaml").write_text(f"members_and_grants_workspace_uuid: {OTHER_WORKSPACE}\n", encoding="utf-8")
    assert named_group_workspace_uuid(steward_root, {GROUP_WORKSPACE_VARIABLE: WORKSPACE}) == OTHER_WORKSPACE


def test_no_named_group_workspace_refuses_to_route(steward_root: Path) -> None:
    with pytest.raises(GroupWorkspaceUnnamed, match="does not route"):
        named_group_workspace_uuid(steward_root, {})


def test_a_name_that_is_not_a_workspace_uuid_is_refused(steward_root: Path) -> None:
    with pytest.raises(GroupWorkspaceUnnamed, match="not a workspace_uuid"):
        named_group_workspace_uuid(steward_root, {GROUP_WORKSPACE_VARIABLE: "/some/path"})


def test_the_request_log_is_in_the_named_workspace_found_through_the_machines_directory(steward_root: Path, group_workspace: Path) -> None:
    assert request_log_root(steward_root, {GROUP_WORKSPACE_VARIABLE: WORKSPACE}) == group_workspace / REQUEST_LOG_DIRECTORY


def test_a_workspace_missing_from_the_machines_directory_is_refused(steward_root: Path, group_workspace: Path) -> None:
    with pytest.raises(GroupWorkspaceUnnamed, match="cannot be found"):
        request_log_root(steward_root, {GROUP_WORKSPACE_VARIABLE: OTHER_WORKSPACE})


# Opening a request and recording routing


def test_opening_a_request_writes_its_first_event(log: RoutingLog) -> None:
    request = open_request(log, "Online table booking", [MEMBER], "the harness session")
    [event] = read_events(log.log_root, request)
    assert event.fields["intent_summary"] == "Online table booking"
    assert event.fields["participant_member_uuids"] == [MEMBER]
    assert event.fields["session_id"] == "steward-session-1"
    assert event.fields["occurred_at"] == "2026-12-09T08:00:00Z"


@pytest.mark.parametrize(
    ("summary", "participants", "conversation", "message"),
    [
        (" ", [MEMBER], "here", "--summary"),
        ("Booking", [], "here", "participant"),
        ("Booking", ["someone"], "here", "member_uuid"),
        ("Booking", [MEMBER], "", "--conversation"),
    ],
)
def test_an_incomplete_request_is_refused(log: RoutingLog, summary: str, participants: list[str], conversation: str, message: str) -> None:
    with pytest.raises(InvalidArgument, match=message):
        open_request(log, summary, participants, conversation)


def test_a_routing_decision_records_the_ask_a_given_confirmation_and_the_engines_producing_its_kind(
    log: RoutingLog, engines: list[RoutableEngine]
) -> None:
    request = open_request(log, "Online table booking", [MEMBER], "here")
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
    request = open_request(log, "Booking", [MEMBER], "here")
    record_routing(log, engines, decision(request, "technical-design", "software-design", ask="booking-design"))
    fields = read_events(log.log_root, request)[-1].fields
    assert (fields["ask"], fields["engine"], fields["engines_producing_kind"]) == ("booking-design", "software-design", ["software-design"])
    assert "second_classification" not in fields
    assert "confirmation" not in fields  # routing never waits for one


def test_a_kind_no_engine_produces_is_refused_for_the_member(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, "Booking", [MEMBER], "here")
    with pytest.raises(NoEngineProducesKind, match="bring the ask to the member"):
        record_routing(log, engines, decision(request, "brochure", "software-product"))
    assert len(read_events(log.log_root, request)) == 1


def test_an_engine_that_does_not_produce_the_kind_is_refused(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, "Booking", [MEMBER], "here")
    with pytest.raises(InvalidArgument, match="does not produce `use-case`; the engines that do: software-product"):
        record_routing(log, engines, decision(request, "use-case", "software-design"))


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda routed: replace(routed, confirmation=Confirmation(MEMBER, "  ")), "--confirmation"),
        (lambda routed: replace(routed, confirmation=Confirmation("the member", "Yes")), "--confirmed-by"),
        (lambda routed: replace(routed, restated_intent=""), "--restated"),
        (lambda routed: replace(routed, asked_in_members_words=""), "--asked"),
        (lambda routed: replace(routed, reason=""), "--reason"),
        (lambda routed: replace(routed, ask="Not An Identifier"), "ask"),
    ],
)
def test_an_incomplete_decision_is_refused(
    log: RoutingLog, engines: list[RoutableEngine], change: Callable[[RoutingDecision], RoutingDecision], message: str
) -> None:
    request = open_request(log, "Booking", [MEMBER], "here")
    with pytest.raises(InvalidArgument, match=message):
        record_routing(log, engines, change(decision(request)))
    assert len(read_events(log.log_root, request)) == 1


def test_routing_needs_an_opened_request_and_a_session(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    with pytest.raises(InvalidArgument, match="never opened"):
        record_routing(log, engines, decision("0190b8a0-0000-7000-9000-000000009999"))
    sessionless = RoutingLog(log.log_root, " ", log.now, log.mint)
    with pytest.raises(InvalidArgument, match="--session-id"):
        open_request(sessionless, "Booking", [MEMBER], "here")


# Corrections


def test_a_correction_records_the_misroute_against_the_decision(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, "Booking", [MEMBER], "here")
    recorded = record_routing(log, engines, decision(request))
    correction = RoutingCorrection(request, recorded.event_uuid, "technical-design", "software-design", "It is already specified", MEMBER)
    correct_routing(log, engines, correction)
    fields = read_events(log.log_root, request)[-1].fields
    assert fields["event_kind"] == ROUTING_CORRECTION
    assert fields["ask"] == recorded.ask
    assert fields["was"] == {"result_kind": "use-case", "engine": "software-product"}
    assert fields["corrected_to"] == {"result_kind": "technical-design", "engine": "software-design"}
    assert fields["corrected_by_member_uuid"] == MEMBER


def test_a_correction_of_an_unknown_decision_or_to_the_same_route_is_refused(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = open_request(log, "Booking", [MEMBER], "here")
    recorded = record_routing(log, engines, decision(request))
    unknown = RoutingCorrection(request, "0190b8a0-0000-7000-9000-000000009999", "technical-design", "software-design", "why", MEMBER)
    with pytest.raises(InvalidArgument, match="no routing decision"):
        correct_routing(log, engines, unknown)
    same = RoutingCorrection(request, recorded.event_uuid, "use-case", "software-product", "why", MEMBER)
    with pytest.raises(InvalidArgument, match="nothing is corrected"):
        correct_routing(log, engines, same)
    nowhere = RoutingCorrection(request, recorded.event_uuid, "brochure", "software-product", "why", MEMBER)
    with pytest.raises(NoEngineProducesKind):
        correct_routing(log, engines, nowhere)


# The request log


def test_an_event_is_written_once_and_needs_a_time_ordered_identifier(log: RoutingLog) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    add_event(log.log_root, request, {"event_uuid": "0190b8a0-0000-7000-9000-000000000002", "event_kind": "request-opened"})
    with pytest.raises(FileExistsError):
        add_event(log.log_root, request, {"event_uuid": "0190b8a0-0000-7000-9000-000000000002", "event_kind": "request-opened"})
    with pytest.raises(InvalidArgument, match="time-ordered"):
        add_event(log.log_root, request, {"event_uuid": MEMBER, "event_kind": "request-opened"})


def test_an_unreadable_event_is_refused_not_skipped(log: RoutingLog) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    directory = log.log_root / "events" / request
    directory.mkdir(parents=True)
    (directory / "0190b8a0-0000-7000-9000-000000000002.yaml").write_text("- a list\n", encoding="utf-8")
    with pytest.raises(InvalidArgument, match="cannot be read"):
        read_events(log.log_root, request)


# Starting the engine's session


def test_the_start_hint_starts_the_engine_in_its_checkout_with_the_requests_queue(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    hint = start_hint(log, engines, request, "software-product", "claude-code")
    assert "tmux new-session -d -s software-product-000000000001" in hint
    product = next(engine for engine in engines if engine.engine_slug == "software-product")
    assert f"-c {product.repository} " in hint
    assert f"{QUEUE_VARIABLE}=" in hint and f"{REQUEST_VARIABLE}={request}" in hint
    assert hint.splitlines()[0].endswith("claude --permission-mode auto")
    assert start_hint(log, engines, request, "software-design", "opencode").splitlines()[0].endswith(" opencode")


def test_the_start_hint_refuses_an_unknown_or_remote_engine_or_harness(log: RoutingLog, engines: list[RoutableEngine]) -> None:
    request = "0190b8a0-0000-7000-9000-000000000001"
    with pytest.raises(InvalidArgument, match="not in this machine's engine catalog"):
        start_hint(log, engines, request, "writing", "claude-code")
    with pytest.raises(InvalidArgument, match="not a local checkout"):
        start_hint(log, engines, request, "software-implementation", "claude-code")
    with pytest.raises(InvalidArgument, match="harness"):
        start_hint(log, engines, request, "software-product", "notepad")


# The command line


SHARED_MINT = minter()


def run(argv: list[str], environment: dict[str, str]) -> int:
    return cli.main(argv, lambda: NOW, SHARED_MINT, environment)


def test_the_command_line_opens_records_corrects_and_hints(
    catalog_cache: Path, steward_root: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    common = ["--steward-root", str(steward_root), "--cache", str(catalog_cache), "--session-id", "s1"]
    environment = {GROUP_WORKSPACE_VARIABLE: WORKSPACE}
    assert run([*common, "catalog"], environment) == 0
    assert "software-product: use-case" in capsys.readouterr().out
    assert run([*common, "open", "--summary", "Booking", "--participant", MEMBER, "--conversation", "here"], environment) == 0
    request = capsys.readouterr().out.split()[2]
    record = [*common, "record", "--request", request, "--asked", "Book a table", "--restated", "Reserve a table"]
    record += ["--engine", "software-product", "--reason", "A new capability"]
    assert run([*record, "--result-kind", "use-case"], environment) == 0
    routed = capsys.readouterr().out
    assert "to software-product" in routed and "report it to the member" in routed
    decision_uuid = routed.split("decision ")[1].split()[0]
    correct = [*common, "correct", "--request", request, "--decision", decision_uuid, "--result-kind", "technical-design"]
    assert run([*correct, "--engine", "software-design", "--reason", "Specified", "--corrected-by", MEMBER], environment) == 0
    assert run([*common, "start-hint", "--request", request, "--engine", "software-design"], environment) == 0
    assert "tmux new-session" in capsys.readouterr().out
    assert len(list((group_workspace / REQUEST_LOG_DIRECTORY / "events" / request).iterdir())) == 3


def test_the_command_line_exits_three_for_a_kind_no_engine_produces_and_two_when_refused(
    catalog_cache: Path, steward_root: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    common = ["--steward-root", str(steward_root), "--cache", str(catalog_cache), "--session-id", "s1"]
    environment = {GROUP_WORKSPACE_VARIABLE: WORKSPACE}
    run([*common, "open", "--summary", "Booking", "--participant", MEMBER, "--conversation", "here"], environment)
    request = capsys.readouterr().out.split()[2]
    record = [*common, "record", "--request", request, "--asked", "a", "--restated", "b"]
    record += ["--engine", "software-product", "--reason", "r"]
    assert run([*record, "--result-kind", "brochure"], environment) == cli.EXIT_NO_ENGINE
    assert "no catalogued engine produces `brochure`" in capsys.readouterr().err
    assert run([*record, "--result-kind", "use-case", "--second-kind", "use-case"], environment) == cli.EXIT_REFUSED
    assert run([*record, "--result-kind", "use-case", "--confirmed-by", MEMBER], environment) == cli.EXIT_REFUSED
    assert "--confirmed-by and --confirmation together" in capsys.readouterr().err
    assert run([*record, "--result-kind", "use-case", "--confirmed-by", MEMBER, "--confirmation", "Yes"], environment) == 0
    assert run([*common, "open", "--summary", "B", "--participant", MEMBER, "--conversation", "here"], {}) == cli.EXIT_REFUSED
    assert "does not route" in capsys.readouterr().err


def test_the_catalog_says_so_when_nothing_is_catalogued(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(["--cache", str(tmp_path / "empty.sqlite"), "catalog"], {}) == 0
    assert "no engine is catalogued" in capsys.readouterr().out
