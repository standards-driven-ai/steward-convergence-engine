"""A request's side branch of the group workspace: written in the steward's own worktree for it, never disturbing the
member's checkout, and holding only new paths that merge without conflict."""

import datetime
import os
import subprocess
from pathlib import Path

import pytest
from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.messages.compose import TO_ENGINE, TO_STEWARD
from convergence_engine_kernel.messages.transport import DirectoryQueue, StreamAddress

from steward_convergence_engine.messages.holders import current_holder, take_hold
from steward_convergence_engine.record_commits import commit_records
from steward_convergence_engine.request_log_branches import (
    SideBranch,
    StewardWorktreeRefused,
    local_branch_name,
    open_side_branch,
    side_branch_name,
)

HOST_A = "4f1c2a9e-0000-4000-8000-0000000000a1"
HOST_B = "4f1c2a9e-0000-4000-8000-0000000000b2"
REQUEST = "0190b8a0-0000-7000-9000-000000000001"
NOW = datetime.datetime(2026, 12, 9, 8, 0, tzinfo=datetime.UTC)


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
def workspace(tmp_path: Path) -> Path:
    root = tmp_path / "group-workspace"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    (root / ".gitignore").write_text(".claude/worktrees/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "start")
    return root.resolve()


def write_and_commit(side: SideBranch, relative: str, text: str) -> Path:
    path = side.worktree / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    commit_records([path], f"Request log: {relative}")
    return path


def test_the_default_branch_is_named_without_its_remote_prefix() -> None:
    assert local_branch_name("origin/main") == "main"
    assert local_branch_name("main") == "main"
    assert local_branch_name("upstream/main") == "upstream/main"


def test_the_side_branch_is_made_from_the_default_branch_in_an_ignored_worktree(workspace: Path) -> None:
    side = open_side_branch(workspace, REQUEST, "origin/main")
    assert (side.branch, side.default_branch) == (f"request-log/{REQUEST}", "main")
    assert side.worktree == workspace / ".claude" / "worktrees" / f"request-log-{REQUEST}"
    assert git(side.worktree, "rev-parse", "HEAD") == git(workspace, "rev-parse", "main")
    assert git(workspace, "status", "--porcelain") == ""
    assert open_side_branch(workspace, REQUEST, "main") == side


def merge_into_main(workspace: Path, branch: str) -> None:
    """As the request log's pull request merges: by a merge commit on the default branch."""
    git(workspace, "merge", "-q", "--no-ff", "-m", f"Merge {branch}", branch)


def test_a_merged_side_branch_starts_again_from_the_default_branch(workspace: Path) -> None:
    side = open_side_branch(workspace, REQUEST, "main")
    write_and_commit(side, "request-log/events/r1/e1.yaml", "a\n")
    merge_into_main(workspace, side.branch)
    assert open_side_branch(workspace, REQUEST, "main") == side
    assert git(side.worktree, "rev-parse", "HEAD") == git(workspace, "rev-parse", "main")
    write_and_commit(side, "request-log/events/r1/e2.yaml", "b\n")
    assert git(workspace, "log", "--format=%s", f"main..{side.branch}").splitlines() == ["Request log: request-log/events/r1/e2.yaml"]


def test_a_side_branch_with_a_commit_still_to_merge_is_left_where_it_is(workspace: Path) -> None:
    side = open_side_branch(workspace, REQUEST, "main")
    write_and_commit(side, "request-log/events/r1/e1.yaml", "a\n")
    merge_into_main(workspace, side.branch)
    open_side_branch(workspace, REQUEST, "main")
    write_and_commit(side, "request-log/events/r1/e2.yaml", "b\n")
    before = git(side.worktree, "rev-parse", "HEAD")
    assert open_side_branch(workspace, REQUEST, "main") == side
    assert git(side.worktree, "rev-parse", "HEAD") == before


def test_a_merged_side_branch_without_its_worktree_is_made_again_from_the_default_branch(workspace: Path) -> None:
    side = open_side_branch(workspace, REQUEST, "main")
    write_and_commit(side, "request-log/events/r1/e1.yaml", "a\n")
    git(workspace, "worktree", "remove", str(side.worktree))
    merge_into_main(workspace, side.branch)
    again = open_side_branch(workspace, REQUEST, "main")
    assert git(again.worktree, "rev-parse", "HEAD") == git(workspace, "rev-parse", "main")


def test_a_side_branch_merged_on_the_remote_starts_again_from_the_remote_default_branch(workspace: Path, tmp_path: Path) -> None:
    """The pull request merged on the host: the member's main is behind, origin/main holds the merge."""
    remote = tmp_path / "remote.git"
    git(tmp_path, "clone", "-q", "--bare", str(workspace), str(remote))
    git(workspace, "remote", "add", "origin", str(remote))
    side = open_side_branch(workspace, REQUEST, "main")
    write_and_commit(side, "request-log/events/r1/e1.yaml", "a\n")
    git(workspace, "push", "-q", "origin", side.branch)
    merged = tmp_path / "merger"
    git(tmp_path, "clone", "-q", str(remote), str(merged))
    git(merged, "merge", "-q", "--no-ff", "-m", "Merge the request log", f"origin/{side.branch}")
    git(merged, "push", "-q", "origin", "main")
    git(workspace, "fetch", "-q", "origin")
    assert open_side_branch(workspace, REQUEST, "main") == side
    assert git(side.worktree, "rev-parse", "HEAD") == git(workspace, "rev-parse", "origin/main")
    assert git(workspace, "rev-parse", "main") != git(workspace, "rev-parse", "origin/main")


@pytest.mark.parametrize(
    "request_identifier", ["booking", "../escape", "0190b8a0-0000-7000-9000-00000000000", "4f1c2a9e-0000-4000-8000-000000000001"]
)
def test_a_request_that_is_not_a_uuid_gets_no_branch_or_worktree(workspace: Path, request_identifier: str) -> None:
    with pytest.raises(InvalidArgument, match="is not a request's UUID"):
        side_branch_name(request_identifier)
    with pytest.raises(InvalidArgument, match="is not a request's UUID"):
        open_side_branch(workspace, request_identifier, "main")
    assert not (workspace / ".claude").exists()
    assert git(workspace, "branch", "--list", "request-log/*") == ""


def test_a_workspace_that_does_not_ignore_the_worktrees_is_refused(
    workspace: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "no-global-config"))  # no machine-wide ignore applies
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "no-xdg-config"))
    (workspace / ".gitignore").unlink()
    with pytest.raises(StewardWorktreeRefused, match=r"add `\.claude/worktrees/` to its \.gitignore on main"):
        open_side_branch(workspace, REQUEST, "main")
    assert not (workspace / ".claude").exists()


def test_a_worktree_on_another_branch_is_refused(workspace: Path) -> None:
    side = open_side_branch(workspace, REQUEST, "main")
    git(side.worktree, "checkout", "-q", "-b", "elsewhere")
    with pytest.raises(StewardWorktreeRefused, match="has elsewhere checked out"):
        open_side_branch(workspace, REQUEST, "main")


def test_a_write_leaves_the_members_checkout_and_the_default_branch_alone(workspace: Path) -> None:
    git(workspace, "checkout", "-q", "-b", "member/work")
    before = git(workspace, "rev-parse", "main")
    side = open_side_branch(workspace, REQUEST, "main")
    write_and_commit(side, "request-log/events/r1/e1.yaml", "a\n")
    assert git(workspace, "show", f"{side.branch}:request-log/events/r1/e1.yaml") == "a\n"
    assert git(workspace, "rev-parse", "main") == before
    assert git(workspace, "symbolic-ref", "--short", "HEAD").strip() == "member/work"
    assert git(workspace, "status", "--porcelain") == ""


def test_two_hosts_records_on_one_requests_branch_merge_without_conflict(workspace: Path, tmp_path: Path) -> None:
    """Each host's events, holder events, messages and acknowledgements go to new paths holding a UUID, so two hosts'
    commits to the same request's branch merge cleanly, and the branch merges into the default branch as its pull
    request would: by merge commits, never a rebase."""
    second_host = tmp_path / "second-host"
    git(tmp_path, "clone", "-q", str(workspace), str(second_host))
    sides = []
    for root, host, number in ((workspace, HOST_A, 1), (second_host, HOST_B, 2)):
        side = open_side_branch(root, REQUEST, "main")
        log_root = side.worktree / "request-log"
        session = f"4f1c2a9e-0000-4000-8000-00000000000{number}"
        minted = iter(f"0190b8a0-0000-7000-9000-0000000{number}{serial:04d}" for serial in range(100))
        take_hold(log_root, REQUEST, session, host, lambda: NOW, minted.__next__, commit_records)
        write_and_commit(side, f"request-log/events/{REQUEST}/{next(minted)}.yaml", f"host: {host}\n")
        queue = DirectoryQueue(log_root / "message-queue")
        message_uuid = next(minted)
        written = [
            queue.append_message(StreamAddress(REQUEST, "software-design", TO_ENGINE), message_uuid, f"{host}\n"),
            queue.add_acknowledgement(
                StreamAddress(REQUEST, "software-design", TO_STEWARD),
                "0190b8a0-0000-7000-9000-000000000099",
                next(minted),
                "outcome: acted-on\n",
            ),
        ]
        commit_records(written, f"Request log: messages from {host}")
        assert written[0].name == f"{message_uuid}.md"
        sides.append(side)
    first = sides[0]
    git(first.worktree, "fetch", "-q", str(second_host), first.branch)
    git(first.worktree, "merge", "--no-ff", "--no-edit", "FETCH_HEAD")
    git(workspace, "merge", "--no-ff", "--no-edit", first.branch)
    tree = git(workspace, "ls-tree", "-r", "--name-only", "main", "request-log").split()
    assert len([name for name in tree if "/holders/" in name]) == 2
    assert len([name for name in tree if "/events/" in name]) == 2
    assert len([name for name in tree if f"/{TO_ENGINE}/messages/" in name]) == 2
    assert len([name for name in tree if "/acknowledgements/" in name]) == 2
    assert git(workspace, "status", "--porcelain") == ""
    with pytest.raises(InvalidArgument, match="not resolved across hosts"):  # backlog:distributed-steward-engine-messaging
        current_holder(workspace / "request-log", REQUEST)
