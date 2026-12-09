"""Where the request log is: in the group workspace named when the steward was brought online.

Effects: reads the steward checkout's `.engine-lint.yaml`, the environment, this machine's workspace directory and the
named workspace through git. The workspace is named by its UUID, never by a path: `members_and_grants_workspace_uuid`
in `.engine-lint.yaml`, else `STEWARD_GROUP_WORKSPACE_UUID`; its path comes from this machine's workspace directory
(`guideline:routing` § The Routing Tool). A workspace that cannot be found is refused, never guessed at.
"""

from collections.abc import Mapping
from pathlib import Path

from convergence_engine_kernel.errors import InvalidArgument, MalformedRecord
from convergence_engine_kernel.grants.workspaces import locate_workspace, read_workspace_directory, workspace_directory_file
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.lint.config import CONFIG_FILE
from convergence_engine_kernel.yaml_loading import YAMLError, load_yaml

GROUP_WORKSPACE_VARIABLE = "STEWARD_GROUP_WORKSPACE_UUID"
LINT_WORKSPACE_KEY = "members_and_grants_workspace_uuid"
REQUEST_LOG_DIRECTORY = "request-log"


class GroupWorkspaceUnnamed(InvalidArgument):
    """No group workspace is named, or the one named cannot be found on this machine: the steward does not route."""


def named_group_workspace_uuid(steward_root: Path, environment: Mapping[str, str]) -> str:
    """The group workspace's UUID: the steward checkout's lint configuration names it, else the environment."""
    named = None
    lint_file = steward_root / CONFIG_FILE
    if lint_file.is_file():
        try:
            settings = load_yaml(lint_file.read_text(encoding="utf-8"))
        except YAMLError as error:
            raise MalformedRecord(f"{CONFIG_FILE} does not parse: {str(error).splitlines()[0]}") from error
        named = settings.get(LINT_WORKSPACE_KEY) if isinstance(settings, dict) else None
    named = named or environment.get(GROUP_WORKSPACE_VARIABLE)
    if not named:
        raise GroupWorkspaceUnnamed(
            f"no group workspace is named, so the steward does not route: set {GROUP_WORKSPACE_VARIABLE} to its workspace_uuid "
            f"(or {LINT_WORKSPACE_KEY} in {CONFIG_FILE}) and list it in this machine's workspace directory"
        )
    if uuid_version(named) != 4:
        raise GroupWorkspaceUnnamed(f"the group workspace `{named}` is not a workspace_uuid (a version 4 UUID)")
    return str(named)


def request_log_root(steward_root: Path, environment: Mapping[str, str]) -> Path:
    """The request log's directory in the named group workspace's checkout on this machine."""
    workspace_uuid = named_group_workspace_uuid(steward_root, environment)
    located = locate_workspace(workspace_uuid, read_workspace_directory(workspace_directory_file()))
    if located.root is None:
        raise GroupWorkspaceUnnamed(f"the group workspace cannot be found: {located.unresolved}")
    return located.root / REQUEST_LOG_DIRECTORY
