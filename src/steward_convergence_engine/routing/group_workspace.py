"""Where the request log is: in the group workspace this machine acts for, never in the steward's own repository.

The kernel names that workspace in this machine's settings (`engine-config machine set-group-workspace`) and finds it
through the machine's workspace directory (`convergence_engine_kernel.machine_settings`). A workspace not named, or not
found, is refused with the command to run, never guessed at (`guideline:routing` § The Routing Tool).

Effects: reads the kernel's machine settings and workspace directory, and the named workspace through git.
"""

from pathlib import Path

from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.machine_settings import machine_group_workspace

from steward_convergence_engine.registries import STEWARD_ROOT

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


def request_log_root() -> Path:
    """The request log's directory in the checkout of the group workspace this machine acts for."""
    located = machine_group_workspace()
    assert located.root is not None  # machine_group_workspace refuses a workspace it did not find
    return require_outside_the_steward(located.root) / REQUEST_LOG_DIRECTORY
