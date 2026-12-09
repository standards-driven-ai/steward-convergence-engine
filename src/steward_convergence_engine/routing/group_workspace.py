"""Where the request log is: in the group workspace this machine acts for, never in the steward's own repository.

The kernel names that workspace in this machine's settings (`engine-config machine set-group-workspace`) and finds it
through the machine's workspace directory (`convergence_engine_kernel.machine_settings`). A workspace not named, or not
found, is refused with the command to run, never guessed at (`guideline:routing` § The Routing Tool). Its checkout must
be on the workspace's default branch (`guideline:reception-and-the-request-log` § The Request Log).

Effects: reads the kernel's machine settings and workspace directory, and the named workspace through git.
"""

import subprocess
from pathlib import Path

from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.machine_settings import machine_group_workspace

from steward_convergence_engine.steward_root import STEWARD_ROOT

REQUEST_LOG_DIRECTORY = "request-log"


class GroupWorkspaceOffItsDefaultBranch(InvalidArgument):
    """The group workspace's checkout is on another branch than its default, where the steward's commits belong."""


class GroupWorkspaceInsideTheSteward(InvalidArgument):
    """The group workspace is, or holds, the steward's own repository, where the steward writes nothing."""


def require_outside_the_steward(root: Path, steward_root: Path = STEWARD_ROOT) -> Path:
    """The workspace root, when it neither is nor holds the steward's repository."""
    resolved = root.resolve()
    if resolved.is_relative_to(steward_root) or steward_root.is_relative_to(resolved):
        raise GroupWorkspaceInsideTheSteward(
            f"the group workspace is at {resolved}, which is or holds the steward's own repository; the steward writes nothing there"
        )
    return resolved


def require_on_default_branch(root: Path, default_branch: str) -> Path:
    """The checkout, when it has its default branch checked out. Assumes the kernel gives that branch as its local name or
    as `origin/<name>`; a branch of a remote named otherwise is refused."""
    expected = default_branch.removeprefix("origin/")
    checked_out = subprocess.run(
        ["git", "-C", str(root), "symbolic-ref", "-q", "--short", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    if checked_out != expected:
        raise GroupWorkspaceOffItsDefaultBranch(
            f"the group workspace at {root} has {checked_out or 'a detached HEAD'} checked out, not its default branch {expected}; "
            f"check out {expected} there before the steward writes"
        )
    return root


def request_log_root() -> Path:
    """The request log's directory in the checkout of the group workspace this machine acts for."""
    located = machine_group_workspace()
    assert located.root is not None and located.branch is not None  # machine_group_workspace refuses what it did not find
    root = require_outside_the_steward(located.root)
    return require_on_default_branch(root, located.branch) / REQUEST_LOG_DIRECTORY
