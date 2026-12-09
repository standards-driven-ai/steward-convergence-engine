"""Committing what the steward writes to the request log, as it is written, and failing loudly when it cannot."""

import os
import subprocess
from pathlib import Path

import pytest

from steward_convergence_engine.record_commits import RecordNotCommitted, commit_records


@pytest.fixture(autouse=True)
def git_outside_any_hook(monkeypatch: pytest.MonkeyPatch) -> None:
    """A git hook running these tests sets GIT_DIR and the like; the test's commits get their own identity."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.org")


def git(root: Path, *arguments: str) -> str:
    return subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    root = tmp_path / "workspace"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    (root / "README.md").write_text("A workspace\n", encoding="utf-8")
    git(root, "add", "README.md")
    git(root, "commit", "-q", "-m", "start")
    return root


def test_the_written_paths_are_committed_and_nothing_else(checkout: Path) -> None:
    event = checkout / "request-log" / "events" / "r1" / "e1.yaml"
    event.parent.mkdir(parents=True)
    event.write_text("event_kind: request-opened\n", encoding="utf-8")
    (checkout / "README.md").write_text("Edited by hand\n", encoding="utf-8")
    (checkout / "unrelated.txt").write_text("x\n", encoding="utf-8")
    git(checkout, "add", "unrelated.txt")
    commit_records([event], "Request log: request-opened for request r1")
    assert git(checkout, "log", "-1", "--format=%s").strip() == "Request log: request-opened for request r1"
    assert git(checkout, "show", "--name-only", "--format=", "HEAD").split() == ["request-log/events/r1/e1.yaml"]
    assert "unrelated.txt" in git(checkout, "diff", "--cached", "--name-only")
    assert "README.md" in git(checkout, "diff", "--name-only")


def test_a_directory_is_committed_with_everything_written_in_it(checkout: Path) -> None:
    queue = checkout / "request-log" / "queue" / "r1"
    (queue / "engine").mkdir(parents=True)
    (queue / "engine" / "1.md").write_text("one\n", encoding="utf-8")
    (queue / "engine" / "2.md").write_text("two\n", encoding="utf-8")
    commit_records([queue], "Request log: messages for request r1")
    assert sorted(git(checkout, "show", "--name-only", "--format=", "HEAD").split()) == [
        "request-log/queue/r1/engine/1.md",
        "request-log/queue/r1/engine/2.md",
    ]


def test_nothing_changed_makes_no_commit(checkout: Path) -> None:
    before = git(checkout, "rev-parse", "HEAD")
    commit_records([checkout / "README.md"], "nothing")
    assert git(checkout, "rev-parse", "HEAD") == before


def test_a_record_outside_a_checkout_is_refused_loudly_and_kept(tmp_path: Path) -> None:
    event = tmp_path / "loose" / "e1.yaml"
    event.parent.mkdir()
    event.write_text("event_kind: request-opened\n", encoding="utf-8")
    with pytest.raises(RecordNotCommitted, match=r"e1\.yaml written but not committed: git add"):
        commit_records([event], "Request log")
    assert event.exists()


def test_a_commit_git_refuses_is_raised(checkout: Path) -> None:
    event = checkout / "e1.yaml"
    event.write_text("x\n", encoding="utf-8")
    (checkout / ".git" / "index.lock").write_text("", encoding="utf-8")
    with pytest.raises(RecordNotCommitted, match="written but not committed"):
        commit_records([event], "Request log")
