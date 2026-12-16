"""Where a request's log is: in the steward's own worktree for the request, of the group workspace this machine acts
for, on the request's side branch, never in the steward's own repository.

The kernel names that workspace in this machine's settings (`engine-config machine set-group-workspace`) and finds it
through the machine's workspace directory (`convergence_engine_kernel.machine_settings`). A workspace not named, or not
found, is refused with the command to run, never guessed at (`guideline:routing` § The Routing Tool). Each write is
committed on the side branch (`request_log_branches`).

Effects: reads the kernel's machine settings and workspace directory, and opens the request's worktree through git.
"""

from dataclasses import dataclass
from pathlib import Path

from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.machine_settings import machine_group_workspace

from steward_convergence_engine.record_commits import CommitRecords, commit_records
from steward_convergence_engine.request_log_branches import open_side_branch
from steward_convergence_engine.steward_root import STEWARD_ROOT

REQUEST_LOG_DIRECTORY = "request-log"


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


@dataclass(frozen=True)
class RequestLogCheckout:
    log_root: Path  # the request log, in the steward's worktree
    commit: CommitRecords  # commits on the side branch


def open_request_log(request_uuid: str) -> RequestLogCheckout:
    """The request log in the steward's worktree for the request, in the group workspace this machine acts for, made
    the first time."""
    located = machine_group_workspace()
    assert located.root is not None and located.branch is not None  # machine_group_workspace refuses what it did not find
    side = open_side_branch(require_outside_the_steward(located.root), request_uuid, located.branch)
    return RequestLogCheckout(side.worktree / REQUEST_LOG_DIRECTORY, commit_records)
