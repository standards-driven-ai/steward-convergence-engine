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
from convergence_engine_kernel.errors import InvalidArgument, MalformedRecord
from convergence_engine_kernel.grants.workspaces import WORKSPACE_DIRECTORY_VARIABLE, read_workspace_directory
from convergence_engine_kernel.messages.operations import QUEUE_VARIABLE, REQUEST_VARIABLE

from steward_convergence_engine.routing import cli
from steward_convergence_engine.routing.catalog import RoutableEngine, engines_producing, routable_engines
from steward_convergence_engine.routing.group_workspace import (
    GROUP_WORKSPACE_VARIABLE,
    REQUEST_LOG_DIRECTORY,
    GroupWorkspaceUnresolved,
    NamedGroupWorkspace,
    named_group_workspace,
    register_workspace,
    request_log_root,
    set_group_workspace,
    steward_settings_file,
    workspace_uuid_at,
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


@pytest.fixture(autouse=True)
def machine_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """This machine's workspace directory, and so the steward's machine setting beside it, kept inside the test."""
    directory = tmp_path / "configuration" / "workspaces.yaml"
    monkeypatch.setenv(WORKSPACE_DIRECTORY_VARIABLE, str(directory))
    return directory


def workspace_checkout(root: Path, workspace_uuid: str) -> Path:
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    identity = {"workspace_uuid": workspace_uuid, "workspace_slug": "group-workspace", "workspace_name": "A group workspace"}
    (root / "workspace.yaml").write_text(yaml.safe_dump(identity, sort_keys=False), encoding="utf-8")
    git(root, "add", "workspace.yaml")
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


def test_the_machine_setting_names_the_group_workspace_without_any_environment(group_workspace: Path) -> None:
    settings_file = set_group_workspace(WORKSPACE)
    assert settings_file == steward_settings_file()
    assert named_group_workspace({}) == NamedGroupWorkspace(WORKSPACE, str(settings_file))
    assert request_log_root({}) == group_workspace / REQUEST_LOG_DIRECTORY


def test_the_environment_overrides_the_machine_setting(group_workspace: Path) -> None:
    set_group_workspace(WORKSPACE)
    assert named_group_workspace({}).workspace_uuid == WORKSPACE
    overridden = named_group_workspace({GROUP_WORKSPACE_VARIABLE: OTHER_WORKSPACE})
    assert overridden == NamedGroupWorkspace(OTHER_WORKSPACE, GROUP_WORKSPACE_VARIABLE)


def test_no_named_group_workspace_refuses_to_route() -> None:
    with pytest.raises(GroupWorkspaceUnresolved, match="does not route"):
        named_group_workspace({})


def test_a_name_that_is_not_a_workspace_uuid_is_refused() -> None:
    with pytest.raises(GroupWorkspaceUnresolved, match="not a workspace_uuid"):
        named_group_workspace({GROUP_WORKSPACE_VARIABLE: "/some/path"})
    with pytest.raises(InvalidArgument, match="not a workspace_uuid"):
        set_group_workspace("/some/path")


def test_a_workspace_missing_from_the_machines_directory_is_refused(group_workspace: Path) -> None:
    with pytest.raises(GroupWorkspaceUnresolved, match="cannot be found"):
        request_log_root({GROUP_WORKSPACE_VARIABLE: OTHER_WORKSPACE})
    with pytest.raises(GroupWorkspaceUnresolved, match="not in this machine's workspace directory"):
        set_group_workspace(OTHER_WORKSPACE)
    assert not steward_settings_file().exists()


def test_a_listed_workspace_whose_identity_is_not_on_its_default_branch_is_named_but_does_not_resolve(
    tmp_path: Path, group_workspace: Path, machine_directory: Path
) -> None:
    unmerged = tmp_path / "unmerged"
    unmerged.mkdir()
    git(unmerged, "init", "-q", "-b", "main")
    register_workspace(OTHER_WORKSPACE, unmerged)
    set_group_workspace(OTHER_WORKSPACE)
    assert named_group_workspace({}).workspace_uuid == OTHER_WORKSPACE
    with pytest.raises(GroupWorkspaceUnresolved, match="cannot be found"):
        request_log_root({})


def test_registering_a_checkout_appends_it_and_keeps_the_directorys_comments(
    tmp_path: Path, group_workspace: Path, machine_directory: Path
) -> None:
    other = workspace_checkout(tmp_path / "other-workspace", OTHER_WORKSPACE)
    assert workspace_uuid_at(other) == OTHER_WORKSPACE
    assert register_workspace(OTHER_WORKSPACE, other) is True
    assert register_workspace(OTHER_WORKSPACE, other) is False
    text = machine_directory.read_text(encoding="utf-8")
    assert text.startswith("# This machine's workspaces.")
    assert read_workspace_directory(machine_directory) == {WORKSPACE: group_workspace, OTHER_WORKSPACE: other}
    with pytest.raises(InvalidArgument, match="is listed"):
        register_workspace(OTHER_WORKSPACE, group_workspace)


def test_registering_into_an_absent_directory_creates_it(tmp_path: Path, machine_directory: Path) -> None:
    checkout = workspace_checkout(tmp_path / "w", WORKSPACE)
    register_workspace(WORKSPACE, checkout)
    assert read_workspace_directory(machine_directory) == {WORKSPACE: checkout}


def test_a_checkout_without_a_workspace_identity_is_refused(tmp_path: Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    git(plain, "init", "-q", "-b", "main")
    (plain / "README.md").write_text("x\n", encoding="utf-8")
    git(plain, "add", "README.md")
    git(plain, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-q", "-m", "x")
    with pytest.raises(InvalidArgument, match=r"no valid workspace\.yaml"):
        workspace_uuid_at(plain)
    with pytest.raises(InvalidArgument, match="not a git checkout"):
        workspace_uuid_at(tmp_path)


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
        ("Booking", ["0190b8a0-0000-7000-9000-000000000001"], "here", "version 4"),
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
    directory = group_workspace / REQUEST_LOG_DIRECTORY / "events" / request
    directory.mkdir(parents=True)
    (directory / "0190b8a0-0000-7000-9000-000000000002.yaml").write_text("event_uuid: [unclosed\n", encoding="utf-8")
    record = ["--cache", str(catalog_cache), "--session-id", "s1", "record", "--request", request, "--asked", "a", "--restated", "b"]
    assert run([*record, "--result-kind", "use-case", "--engine", "software-product", "--reason", "r"], {}) == cli.EXIT_REFUSED
    assert "does not parse" in capsys.readouterr().err


@pytest.mark.parametrize(("text", "message"), [("- a list\n", "holds a mapping"), ("group_workspace_uuid: [unclosed\n", "does not parse")])
def test_a_malformed_steward_machine_setting_is_refused(
    group_workspace: Path, text: str, message: str, capsys: pytest.CaptureFixture[str]
) -> None:
    steward_settings_file().write_text(text, encoding="utf-8")
    with pytest.raises(MalformedRecord, match=message):
        named_group_workspace({})
    assert run(["workspace", "show"], {}) == cli.EXIT_REFUSED
    assert message in capsys.readouterr().err


def test_a_malformed_workspace_identity_is_refused(tmp_path: Path, machine_directory: Path, capsys: pytest.CaptureFixture[str]) -> None:
    checkout = tmp_path / "broken"
    checkout.mkdir()
    git(checkout, "init", "-q", "-b", "main")
    (checkout / "workspace.yaml").write_text("workspace_uuid: [unclosed\n", encoding="utf-8")
    git(checkout, "add", "workspace.yaml")
    git(checkout, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-q", "-m", "broken")
    with pytest.raises(MalformedRecord, match="does not parse"):
        workspace_uuid_at(checkout)
    assert run(["workspace", "set-group", str(checkout)], {}) == cli.EXIT_REFUSED
    assert "does not parse" in capsys.readouterr().err
    assert not machine_directory.exists()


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
    catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    common = ["--cache", str(catalog_cache), "--session-id", "s1"]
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
    catalog_cache: Path, group_workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    common = ["--cache", str(catalog_cache), "--session-id", "s1"]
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


def test_the_command_line_sets_and_shows_the_group_workspace_from_a_checkout(
    tmp_path: Path, machine_directory: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    checkout = workspace_checkout(tmp_path / "group-workspace", WORKSPACE)
    assert run(["workspace", "set-group", str(checkout)], {}) == 0
    shown = capsys.readouterr().out
    assert f"listed workspace {WORKSPACE}" in shown and f"request log: {checkout / REQUEST_LOG_DIRECTORY}" in shown
    assert run(["workspace", "set-group", WORKSPACE], {}) == 0
    assert "listed workspace" not in capsys.readouterr().out
    assert run(["workspace", "show"], {}) == 0
    assert f"named in {steward_settings_file()}" in capsys.readouterr().out
    assert run(["workspace", "set-group", OTHER_WORKSPACE], {}) == cli.EXIT_REFUSED


def test_the_catalog_says_so_when_nothing_is_catalogued(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(["--cache", str(tmp_path / "empty.sqlite"), "catalog"], {}) == 0
    assert "no engine is catalogued" in capsys.readouterr().out
