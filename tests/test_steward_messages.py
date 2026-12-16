"""The steward's side of the message queue: the engine session's environment, holding a request and its epoch, reading
and acknowledging engines' messages written by the kernel's engine-signal, sending with the epoch, and asking back a
message that failed the framing check instead of routing it."""

import datetime
import hashlib
import shutil
import threading
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Any

import pytest
import yaml
from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.discovery.manifest import EngineManifest
from convergence_engine_kernel.errors import InvalidArgument, MalformedRecord
from convergence_engine_kernel.front_matter import parse_front_matter, split_front_matter
from convergence_engine_kernel.grants.workspaces import WORKSPACE_DIRECTORY_VARIABLE
from convergence_engine_kernel.machine_settings import mint_host_uuid
from convergence_engine_kernel.messages.compose import (
    TO_ENGINE,
    TO_STEWARD,
    EngineMessageHeader,
    FramingAnswer,
    MessageDraft,
    engine_message_text,
    read_message,
)
from convergence_engine_kernel.messages.kinds import ENGINE as ENGINE_SENDER
from convergence_engine_kernel.messages.kinds import STEWARD as STEWARD_SENDER
from convergence_engine_kernel.messages.kinds import message_kinds
from convergence_engine_kernel.messages.operations import ACTED_ON, DEFERRED, QUEUE_VARIABLE, REJECTED, REQUEST_VARIABLE
from convergence_engine_kernel.messages.transport import ACKNOWLEDGEMENTS, MESSAGES, AlreadyAcknowledged, DirectoryQueue, StreamAddress

from steward_convergence_engine.messages import cli, holders
from steward_convergence_engine.messages.holders import Holder, NotTheHolder, current_holder, require_holder, take_hold
from steward_convergence_engine.messages.steward_mail import (
    QUEUE,
    StewardSession,
    acknowledge,
    ask_back,
    engine_session_environment,
    engines_with_streams,
    kinds_sent_by,
    read_engine_mail,
    send_to_engine,
)
from steward_convergence_engine.routing.group_workspace import RequestLogCheckout
from steward_convergence_engine.routing.request_log import read_events

REQUEST = "0190b8a0-0000-7000-8000-000000000001"
ENGINE = "software-design"
FAILED_NEED = "01a2546f-53ab-70ce-85a8-edb104a23873"  # written by engine-signal after two failed revisions
PASSED_READY = "01a2546f-56c2-7230-8fc5-40d77f4c376d"  # written by engine-signal, passed
FIXTURE_QUEUE = Path(__file__).parent / "fixtures" / "engine-signal-queue"
NOW = datetime.datetime(2026, 12, 8, 9, 30, tzinfo=datetime.UTC)
HOST = "4f1c2a9e-0000-4000-8000-0000000000a5"


def minter() -> Callable[[], str]:
    counter: Iterator[int] = iter(range(1, 10_000))
    return lambda: f"0190b8a0-0000-7000-9000-{next(counter):012d}"


def sid(label: str) -> str:
    """A steward session's UUID (version 4) for a label, the same each time."""
    return f"4f1c2a9e-0000-4000-8000-{hashlib.sha256(label.encode()).hexdigest()[:12]}"


COMMITS: list[tuple[list[Path], str]] = []


def record_commit(paths: Sequence[Path], message: str) -> None:
    COMMITS.append((list(paths), message))


@pytest.fixture(autouse=True)
def no_commits_carried_over() -> None:
    COMMITS.clear()


@pytest.fixture(autouse=True)
def machine_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """This machine's workspace directory, and so the kernel's machine settings beside it, kept inside the test."""
    directory = tmp_path / "configuration" / "workspaces.yaml"
    monkeypatch.setenv(WORKSPACE_DIRECTORY_VARIABLE, str(directory))
    return directory


@pytest.fixture
def log_root(tmp_path: Path) -> Path:
    shutil.copytree(FIXTURE_QUEUE, tmp_path / QUEUE)
    return tmp_path


def session(log_root: Path, label: str = "steward-session-a") -> StewardSession:
    return StewardSession(log_root, REQUEST, sid(label), lambda: NOW, minter(), record_commit)


def holding(log_root: Path, label: str = "steward-session-a") -> StewardSession:
    take_hold(log_root, REQUEST, sid(label), HOST, lambda: NOW, minter(), record_commit)
    return session(log_root, label)


def header(text: str) -> dict[str, Any]:
    split = split_front_matter(text)
    assert split.front_matter_text is not None
    fields = parse_front_matter(split.front_matter_text).fields
    assert fields is not None
    return fields


def to_engine(log_root: Path) -> list[dict[str, Any]]:
    return [header(stored.text) for stored in DirectoryQueue(log_root / QUEUE).messages(StreamAddress(REQUEST, ENGINE, TO_ENGINE))]


def holder_event(log_root: Path, epoch: int) -> Path:
    [path] = (log_root / "holders" / REQUEST).glob(f"{epoch:06d}-*.yaml")
    return path


def acknowledgement_path(log_root: Path, message_uuid: str) -> Path:
    """The one acknowledgement of a message, named by the message's UUID and then its own."""
    [path] = (log_root / QUEUE / REQUEST / ENGINE / TO_STEWARD / ACKNOWLEDGEMENTS).glob(f"{message_uuid}-*.yaml")
    return path


def acknowledgement(log_root: Path, message_uuid: str) -> dict[str, Any]:
    path = acknowledgement_path(log_root, message_uuid)
    loaded: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return loaded


# The environment an engine session starts with


def test_an_engine_session_is_given_the_queue_and_the_request(log_root: Path) -> None:
    environment = engine_session_environment(session(log_root))
    assert environment == {QUEUE_VARIABLE: (log_root / QUEUE).resolve().as_uri(), REQUEST_VARIABLE: REQUEST}


def test_a_request_that_is_not_an_identifier_gets_no_environment(log_root: Path) -> None:
    with pytest.raises(InvalidArgument):
        engine_session_environment(StewardSession(log_root, "../x", sid("s"), lambda: NOW, minter(), record_commit))


# Holding a request


def test_the_first_hold_is_epoch_one_and_holding_again_keeps_it(log_root: Path) -> None:
    assert take_hold(log_root, REQUEST, sid("a"), HOST, lambda: NOW, minter(), record_commit).epoch == 1
    assert take_hold(log_root, REQUEST, sid("a"), HOST, lambda: NOW, minter(), record_commit).epoch == 1
    assert current_holder(log_root, REQUEST) is not None


def test_a_new_holder_raises_the_epoch_and_the_replaced_session_writes_nothing(log_root: Path) -> None:
    replaced = holding(log_root, "a")
    take_hold(log_root, REQUEST, sid("b"), HOST, lambda: NOW, minter(), record_commit)
    assert require_holder(log_root, REQUEST, sid("b")).epoch == 2
    event = yaml.safe_load(holder_event(log_root, 2).read_text())
    assert event["replaces_session_uuid"] == sid("a") and event["host_uuid"] == HOST and event["taken_at"] == "2026-12-08T09:30:00Z"
    for write in (
        lambda: read_engine_mail(replaced),
        lambda: acknowledge(replaced, ENGINE, PASSED_READY, ACTED_ON, "integrated"),
        lambda: send_to_engine(replaced, ENGINE, "cancel", "Stop."),
        lambda: ask_back(replaced, ENGINE, FAILED_NEED, "Which page?"),
    ):
        with pytest.raises(NotTheHolder, match="epoch 2"):
            write()
    assert to_engine(log_root) == []


def test_with_no_holder_nothing_is_written(log_root: Path) -> None:
    with pytest.raises(NotTheHolder, match="take the hold"):
        send_to_engine(session(log_root), ENGINE, "cancel", "Stop.")


def test_two_sessions_taking_the_hold_at_once_get_different_epochs(log_root: Path) -> None:
    holding(log_root, "first")
    results: list[int | str] = []

    def take(session_id: str) -> None:
        try:
            results.append(take_hold(log_root, REQUEST, sid(session_id), HOST, lambda: NOW, minter(), record_commit).epoch)
        except NotTheHolder as error:
            results.append(str(error))

    threads = [threading.Thread(target=take, args=(f"s{number}",)) for number in range(6)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    epochs = [result for result in results if isinstance(result, int)]
    assert len(epochs) == len(set(epochs))
    assert len(list((log_root / "holders" / REQUEST).iterdir())) == 1 + len(epochs)


@pytest.mark.parametrize("request_identifier", ["booking", "4f1c2a9e-0000-4000-8000-000000000001"])
def test_a_request_that_is_not_a_version_7_uuid_is_refused_by_the_holders_the_events_and_the_queue(
    log_root: Path, request_identifier: str
) -> None:
    request_uuid = request_identifier
    refused = "is not a request's UUID"
    with pytest.raises(InvalidArgument, match=refused):
        take_hold(log_root, request_uuid, sid("a"), HOST, lambda: NOW, minter(), record_commit)
    with pytest.raises(InvalidArgument, match=refused):
        current_holder(log_root, request_uuid)
    with pytest.raises(InvalidArgument, match=refused):
        read_events(log_root, request_uuid)
    with pytest.raises(InvalidArgument, match=refused):
        engines_with_streams(DirectoryQueue(log_root / QUEUE), request_uuid)
    with pytest.raises(InvalidArgument, match=refused):
        engine_session_environment(StewardSession(log_root, request_uuid, sid("a"), lambda: NOW, minter(), record_commit))
    assert not (log_root / "holders").exists()


def test_two_holder_events_at_one_epoch_are_refused_as_unresolved(log_root: Path) -> None:
    directory = log_root / "holders" / REQUEST
    directory.mkdir(parents=True)
    for event_uuid, label in (("0190b8a0-0000-7000-9000-000000000001", "a"), ("0190b8a0-0000-7000-9000-000000000002", "b")):
        (directory / f"000001-{event_uuid}.yaml").write_text(yaml.safe_dump({"session_uuid": sid(label)}), encoding="utf-8")
    with pytest.raises(InvalidArgument, match="2 holder events at epoch 1; which one holds is not resolved across hosts"):
        current_holder(log_root, REQUEST)
    (directory / "000002-0190b8a0-0000-7000-9000-000000000003.yaml").write_text(
        yaml.safe_dump({"session_uuid": sid("b")}), encoding="utf-8"
    )
    assert current_holder(log_root, REQUEST) == Holder(2, sid("b"))


def test_a_taker_whose_epoch_was_taken_meanwhile_is_refused(log_root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    holding(log_root, "first")
    take_hold(log_root, REQUEST, sid("second"), HOST, lambda: NOW, minter(), record_commit)
    reads = iter([Holder(1, sid("first"))])  # read before the second session's epoch 2 landed
    real_read = holders.current_holder
    monkeypatch.setattr(holders, "current_holder", lambda root, request_uuid: next(reads, None) or real_read(root, request_uuid))
    with pytest.raises(NotTheHolder, match="at epoch 2 first"):
        take_hold(log_root, REQUEST, sid("third"), HOST, lambda: NOW, minter(), record_commit)
    assert len(list((log_root / "holders" / REQUEST).iterdir())) == 2


@pytest.mark.parametrize("session_uuid", [" ", "steward-session-a", "0190b8a0-0000-7000-9000-000000000001"])
def test_only_a_steward_session_uuid_can_take_the_hold(log_root: Path, session_uuid: str) -> None:
    with pytest.raises(InvalidArgument, match="--session-uuid"):
        take_hold(log_root, REQUEST, session_uuid, HOST, lambda: NOW, minter(), record_commit)
    assert COMMITS == []


def test_each_write_is_committed_as_it_is_made(log_root: Path) -> None:
    steward = holding(log_root)
    assert [([holder_event(log_root, 1)], f"Request log: holder epoch 1 for request {REQUEST}")] == COMMITS
    read_engine_mail(steward)
    assert len(COMMITS) == 1
    acknowledge(steward, ENGINE, PASSED_READY, ACTED_ON, "integrated")
    send_to_engine(steward, ENGINE, "cancel", "Stop.")
    ask_back(steward, ENGINE, FAILED_NEED, "Which page?")
    queue_commits = COMMITS[1:]
    stream = log_root / QUEUE / REQUEST / ENGINE
    sent = sorted((stream / TO_ENGINE / MESSAGES).iterdir())
    assert [paths for paths, _ in queue_commits] == [
        [acknowledgement_path(log_root, PASSED_READY)],
        [sent[0]],
        [sent[1]],
        [acknowledgement_path(log_root, FAILED_NEED)],
    ]
    assert all(path.is_file() for paths, _ in queue_commits for path in paths)
    messages = [message.removesuffix(f" for request {REQUEST}") for _, message in queue_commits]
    assert messages[0] == f"Request log: {ENGINE} message {PASSED_READY} acted-on"
    assert messages[1].startswith("Request log: cancel ") and messages[1].endswith(f" to {ENGINE}")
    assert messages[2].startswith("Request log: question ")
    assert messages[3] == f"Request log: {ENGINE} message {FAILED_NEED} asked back"


def test_a_session_already_holding_commits_nothing_new(log_root: Path) -> None:
    holding(log_root)
    holding(log_root)
    assert len(COMMITS) == 1


# Reading engine-signal's messages


def test_a_passed_message_is_routable_and_a_failed_one_is_asked_back(log_root: Path) -> None:
    mail = read_engine_mail(holding(log_root))
    assert [message.stored.message_uuid for message in mail.routable] == [PASSED_READY]
    assert [message.stored.message_uuid for message in mail.ask_back] == [FAILED_NEED]
    assert mail.rejected == []
    assert mail.routable[0].header["kind"] == "ready" and mail.routable[0].body == "Ready on design/logo."


def test_an_acknowledged_message_is_not_offered_again_or_acknowledged_twice(log_root: Path) -> None:
    steward = holding(log_root)
    acknowledge(steward, ENGINE, PASSED_READY, ACTED_ON, "integrated design/logo")
    assert read_engine_mail(steward).routable == []
    assert acknowledgement(log_root, PASSED_READY)["outcome"] == ACTED_ON
    with pytest.raises(AlreadyAcknowledged):
        acknowledge(steward, ENGINE, PASSED_READY, DEFERRED, "later")


def test_acknowledging_needs_a_note_and_a_message_that_exists(log_root: Path) -> None:
    steward = holding(log_root)
    with pytest.raises(InvalidArgument, match="--reason"):
        acknowledge(steward, ENGINE, PASSED_READY, DEFERRED, " ")
    with pytest.raises(InvalidArgument, match="sent no message"):
        acknowledge(steward, ENGINE, "0190b8a0-0000-7000-9000-000000000999", ACTED_ON, "done")


def write_engine_message(log_root: Path, message_uuid: str, text: str) -> None:
    directory = log_root / QUEUE / REQUEST / ENGINE / TO_STEWARD / MESSAGES
    (directory / f"{message_uuid}.md").write_text(text, encoding="utf-8")


def engine_text(message_uuid: str, **changes: object) -> str:
    fields: dict[str, object] = {
        "message_uuid": message_uuid,
        "request": REQUEST,
        "engine": ENGINE,
        "direction": TO_STEWARD,
        "kind": "blocked",
        "framing_check": "passed",
    } | changes
    return f"---\n{yaml.safe_dump(fields)}---\n\nBlocked on the palette.\n"


def test_unreadable_mail_is_rejected_where_the_engine_sees_it(log_root: Path) -> None:
    for number, changes in ((1, {"kind": "cancel"}), (2, {"engine": "other"}), (3, {"framing_check": None})):
        uuid = f"0190b8a0-0000-7000-a000-{number:012d}"
        write_engine_message(log_root, uuid, engine_text(uuid, **changes))
    write_engine_message(log_root, "0190b8a0-0000-7000-a000-000000000004", "no header\n")
    mail = read_engine_mail(holding(log_root))
    reasons = {uuid: why for _, uuid, why in mail.rejected}
    assert "not a kind an engine sends" in reasons["0190b8a0-0000-7000-a000-000000000001"]
    assert "engine" in reasons["0190b8a0-0000-7000-a000-000000000002"]
    assert "framing_check" in reasons["0190b8a0-0000-7000-a000-000000000003"]
    assert "header" in reasons["0190b8a0-0000-7000-a000-000000000004"]
    assert acknowledgement(log_root, "0190b8a0-0000-7000-a000-000000000004")["outcome"] == REJECTED
    acknowledgements = log_root / QUEUE / REQUEST / ENGINE / TO_STEWARD / ACKNOWLEDGEMENTS
    rejected_acknowledgement_paths = sorted(
        path for number in range(1, 5) for path in acknowledgements.glob(f"0190b8a0-0000-7000-a000-{number:012d}-*.yaml")
    )
    assert len(rejected_acknowledgement_paths) == 4
    assert len(COMMITS) == 2  # the hold, then the rejections together
    paths, message = COMMITS[-1]
    assert (sorted(paths), message) == (rejected_acknowledgement_paths, f"Request log: engine messages rejected for request {REQUEST}")


def test_mail_is_offered_in_the_order_of_its_uuids_not_its_arrival(log_root: Path) -> None:
    later, earlier = "01a2546f-ffff-7000-a000-000000000002", "01a2546f-ffff-7000-a000-000000000001"
    for uuid in (later, earlier):
        write_engine_message(log_root, uuid, engine_text(uuid))
    mail = read_engine_mail(holding(log_root))
    assert [message.stored.message_uuid for message in mail.routable] == [PASSED_READY, earlier, later]


def test_a_message_named_by_sequence_is_refused_not_skipped(log_root: Path) -> None:
    uuid = "0190b8a0-0000-7000-a000-000000000005"
    directory = log_root / QUEUE / REQUEST / ENGINE / TO_STEWARD / MESSAGES
    (directory / f"000003-{uuid}.md").write_text(engine_text(uuid), encoding="utf-8")
    with pytest.raises(MalformedRecord, match="earlier layout"):
        read_engine_mail(holding(log_root))


# The framing_check: failed path


def test_a_failed_message_is_never_acted_on_as_framed(log_root: Path) -> None:
    with pytest.raises(InvalidArgument, match="ask-back"):
        acknowledge(holding(log_root), ENGINE, FAILED_NEED, ACTED_ON, "routed to the visual engine")


def test_a_failed_message_is_asked_back_once_with_the_holder_epoch(log_root: Path) -> None:
    steward = holding(log_root)
    reply = ask_back(steward, ENGINE, FAILED_NEED, "Which page's header is the mark for, and in which colours?")
    [sent] = to_engine(log_root)
    assert sent["message_uuid"] == reply and sent["kind"] == "question" and sent["reply_to"] == FAILED_NEED
    assert sent["holder_epoch"] == 1 and sent["direction"] == TO_ENGINE and sent["authentication"] == ""
    assert "sequence" not in sent
    assert "not routed" in acknowledgement(log_root, FAILED_NEED)["note"]
    assert ask_back(steward, ENGINE, FAILED_NEED, "Again?") == reply  # a repeat sends nothing new
    assert len(to_engine(log_root)) == 1
    assert read_engine_mail(steward).ask_back == []


def test_a_passed_message_is_not_asked_back_and_a_question_is_needed(log_root: Path) -> None:
    steward = holding(log_root)
    with pytest.raises(InvalidArgument, match="route it as framed"):
        ask_back(steward, ENGINE, PASSED_READY, "Why?")
    with pytest.raises(InvalidArgument, match="--question"):
        ask_back(steward, ENGINE, FAILED_NEED, " ")


def test_a_message_sent_after_a_new_holder_carries_the_newer_epoch(log_root: Path) -> None:
    holding(log_root, "a")
    successor = holding(log_root, "b")
    send_to_engine(successor, ENGINE, "status-request", "Where does ask-2 stand?", ask_identifier="ask-2")
    assert [message["holder_epoch"] for message in to_engine(log_root)] == [2]


@pytest.mark.parametrize(
    ("kind", "body", "reply_to", "message"),
    [("need", "x", None, "not a kind the steward sends"), ("cancel", " ", None, "body is empty"), ("answer", "x", "nope", "reply_to")],
)
def test_a_steward_message_outside_the_standard_is_refused(
    log_root: Path, kind: str, body: str, reply_to: str | None, message: str
) -> None:
    with pytest.raises(InvalidArgument, match=message):
        send_to_engine(holding(log_root), ENGINE, kind, body, reply_to=reply_to)
    assert to_engine(log_root) == []


def test_the_kinds_each_side_sends_are_the_pinned_kernels() -> None:
    kernel_kinds = message_kinds()
    for sender in (ENGINE_SENDER, STEWARD_SENDER):
        assert kinds_sent_by(sender) == {kind.kind for kind in kernel_kinds.values() if kind.is_sent_by(sender)}
    assert kinds_sent_by(ENGINE_SENDER) & kinds_sent_by(STEWARD_SENDER) == {"question"}
    assert "need" not in kinds_sent_by(STEWARD_SENDER) and "answer" not in kinds_sent_by(ENGINE_SENDER)


def test_every_fixture_is_what_the_pinned_engine_signal_writes() -> None:
    """The fixtures were written by engine-signal; each is rebuilt from its header by the pinned kernel's writer, so a
    change to the kernel's message format fails here until the fixtures are written again."""
    fixtures = sorted(FIXTURE_QUEUE.rglob("*.md"))
    assert fixtures
    for path in fixtures:
        fields, body = read_message(path.read_text(encoding="utf-8"))
        draft = MessageDraft(fields["kind"], fields["fields"], body, fields.get("ask"), fields.get("reply_to"))
        answers = tuple(
            FramingAnswer(answer["revision"], answer["answer"] == "yes", answer["answered_by"], answer["model"], answer["seconds"])
            for answer in fields["framing_check_answers"]
        )
        header = EngineMessageHeader(fields["message_uuid"], fields["request"], fields["engine"], fields["sent_at"], answers)
        assert engine_message_text(draft, header) == path.read_text(encoding="utf-8"), path.name


def test_engines_are_listed_from_the_request_directory_only(log_root: Path) -> None:
    queue = DirectoryQueue(log_root / "another-queue")
    assert engines_with_streams(queue, REQUEST) == []
    (queue.root / REQUEST / ENGINE / TO_STEWARD).mkdir(parents=True)
    (queue.root / REQUEST / "Not-An-Identifier").mkdir()
    (queue.root / REQUEST / "a-file").write_text("", encoding="utf-8")
    assert engines_with_streams(queue, REQUEST) == [ENGINE]
    with pytest.raises(InvalidArgument, match="is not a request's UUID"):
        engines_with_streams(queue, "../escape")


# The command line


def catalog_with(log_root: Path, *slugs: str) -> Path:
    path = log_root / "catalogs.sqlite"
    conn = cache.open_cache(path)
    for number, slug in enumerate(slugs, start=1):
        found = EngineManifest(
            str(log_root / slug), "a" * 40, f"4f1c2a9e-0000-4000-8000-{number:012d}", slug, slug, "Purpose", "0.1.0", (), (), ()
        )
        cache.store_direct_read(conn, found, NOW)
    conn.close()
    return path


def run(log_root: Path, *argv: str) -> int:
    common = ["--request", REQUEST, "--session-uuid", sid("steward-session-a"), "--cache", str(catalog_with(log_root, ENGINE))]
    return cli.main([*common, *argv], lambda: NOW, minter(), lambda request_uuid: RequestLogCheckout(log_root, record_commit))


def test_the_command_line_sends_only_to_a_catalogued_engine(log_root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mint_host_uuid()
    assert run(log_root, "hold") == 0
    assert run(log_root, "send", "software-product", "cancel", "--body", "Stop.") == cli.EXIT_REFUSED
    assert "not in this machine's engine catalog (catalogued: software-design)" in capsys.readouterr().err
    assert not (log_root / QUEUE / REQUEST / "software-product").exists()
    assert run(log_root, "send", ENGINE, "cancel", "--body", "Stop.") == 0
    assert [header["kind"] for header in to_engine(log_root)] == ["cancel"]


def test_the_command_line_holds_as_this_machines_host_and_refuses_without_one(log_root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(log_root, "hold") == cli.EXIT_REFUSED
    assert "mint-host-uuid" in capsys.readouterr().err
    assert not (log_root / "holders").exists()
    minted = mint_host_uuid()
    assert run(log_root, "hold") == 0
    assert yaml.safe_load(holder_event(log_root, 1).read_text())["host_uuid"] == minted


def test_the_command_line_refuses_a_session_without_its_uuid(log_root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mint_host_uuid()
    argv = ["--request", REQUEST, "--session-uuid", "steward-session-a", "hold"]
    assert cli.main(argv, lambda: NOW, minter(), lambda request_uuid: RequestLogCheckout(log_root, record_commit)) == cli.EXIT_REFUSED
    assert "--session-uuid" in capsys.readouterr().err
    assert COMMITS == []


def test_the_command_line_holds_reads_asks_back_and_refuses_a_replaced_session(log_root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mint_host_uuid()
    assert run(log_root, "environment") == 0
    assert f"{REQUEST_VARIABLE}={REQUEST}" in capsys.readouterr().out
    assert run(log_root, "hold") == 0
    assert "epoch 1" in capsys.readouterr().out
    assert run(log_root, "mail") == 0
    assert "ASK BACK" in capsys.readouterr().out
    assert run(log_root, "ack", ENGINE, FAILED_NEED, "--note", "routed") == cli.EXIT_REFUSED
    assert run(log_root, "ask-back", ENGINE, FAILED_NEED, "--question", "Which page?") == 0
    assert run(log_root, "ack", ENGINE, PASSED_READY, "--note", "integrated") == 0
    capsys.readouterr()
    assert run(log_root, "mail") == 0
    assert "no unread messages" in capsys.readouterr().out
    take_hold(log_root, REQUEST, sid("steward-session-b"), HOST, lambda: NOW, minter(), record_commit)
    assert run(log_root, "send", ENGINE, "cancel", "--body", "Stop.") == cli.EXIT_REFUSED
    assert "epoch 2" in capsys.readouterr().err
