"""A request's side branch of the group workspace, in the steward's own worktree for that request.

The steward writes and commits each request's log in its own worktree of the group workspace, on that request's side
branch, so the member's checkout is never disturbed. The side branch is the request's pull request,
merged with a merge commit (`guideline:reception-and-the-request-log` § The Request Log). A side branch whose every commit
is already on the default branch has merged: the next write starts it again from there, so it goes in a new pull request
(§ The Request Log). Nothing here fetches, merges into the default branch, rebases or pushes.

Effects: runs git in the group workspace.
"""

import subprocess
from dataclasses import dataclass
from pathlib import Path

from convergence_engine_kernel.errors import KernelError

from steward_convergence_engine.identifiers import require_request_uuid

SIDE_BRANCH_PREFIX = "request-log/"
WORKTREES_DIRECTORY = Path(".claude") / "worktrees"


class StewardWorktreeRefused(KernelError):
    """The steward's worktree of the group workspace cannot be made or used without disturbing the member's checkout."""


@dataclass(frozen=True)
class SideBranch:
    workspace_root: Path  # the member's checkout of the group workspace
    worktree: Path  # the steward's own worktree, on `branch`
    branch: str  # request-log/<request_uuid>
    default_branch: str  # the local name of the workspace's default branch, the side branch's start


def _git(checkout: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(checkout), *arguments], capture_output=True, text=True, check=False)


def _output(checkout: Path, *arguments: str) -> str | None:
    done = _git(checkout, *arguments)
    return done.stdout.strip() if done.returncode == 0 else None


def local_branch_name(default_branch: str) -> str:
    """The local name of the default branch the kernel gives. Assumes it is given as its local name or as
    `origin/<name>`; a branch of a remote named otherwise is not recognized as local."""
    return default_branch.removeprefix("origin/")


def side_branch_name(request_uuid: str) -> str:
    require_request_uuid(request_uuid)
    return f"{SIDE_BRANCH_PREFIX}{request_uuid}"


def _merged_into(checkout: Path, branch: str, default: str) -> str | None:
    """The default branch, remote-tracking first, that already holds every commit of the side branch; None while the side
    branch holds a commit the default branch lacks."""
    for ref in (f"refs/remotes/origin/{default}", f"refs/heads/{default}"):
        if _git(checkout, "rev-parse", "--verify", "-q", ref).returncode != 0:
            continue
        if _git(checkout, "merge-base", "--is-ancestor", f"refs/heads/{branch}", ref).returncode == 0:
            return ref
    return None


def open_side_branch(workspace_root: Path, request_uuid: str, default_branch: str) -> SideBranch:
    """The steward's worktree on the request's side branch, made from the default branch the first time, and started
    again from it once the side branch has merged."""
    branch = side_branch_name(request_uuid)
    default = local_branch_name(default_branch)
    worktree = workspace_root / WORKTREES_DIRECTORY / branch.replace("/", "-")
    if _git(workspace_root, "check-ignore", "-q", str(worktree)).returncode != 0:
        raise StewardWorktreeRefused(
            f"the group workspace does not git-ignore {WORKTREES_DIRECTORY}/, where the steward keeps its worktree; "
            f"add `{WORKTREES_DIRECTORY}/` to its .gitignore on {default}"
        )
    if worktree.is_dir():
        checked_out = _output(worktree, "symbolic-ref", "-q", "--short", "HEAD")
        if checked_out != branch:
            raise StewardWorktreeRefused(f"{worktree} has {checked_out or 'a detached HEAD'} checked out, not {branch}")
        merged_into = _merged_into(workspace_root, branch, default)
        if merged_into is not None:
            moved = _git(worktree, "merge", "--ff-only", "-q", merged_into)
            if moved.returncode != 0:
                raise StewardWorktreeRefused(f"{branch} has merged but cannot start again from {merged_into}: {moved.stderr.strip()}")
        return SideBranch(workspace_root, worktree, branch, default)
    _git(workspace_root, "worktree", "prune")
    exists = _git(workspace_root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}").returncode == 0
    merged_into = _merged_into(workspace_root, branch, default) if exists else None
    if not exists:
        start = ["-b", branch, default]
    elif merged_into is not None:
        start = ["-B", branch, merged_into]  # every commit of the branch is on merged_into, so nothing is lost
    else:
        start = [branch]
    made = _git(workspace_root, "worktree", "add", "-q", str(worktree), *start)
    if made.returncode != 0:
        raise StewardWorktreeRefused(f"the steward's worktree {worktree} cannot be made: {made.stderr.strip()}")
    return SideBranch(workspace_root, worktree, branch, default)
