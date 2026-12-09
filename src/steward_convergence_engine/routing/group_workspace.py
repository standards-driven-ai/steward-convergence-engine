"""Where the request log is: in the group workspace named when the steward was brought online, never in the steward's
own repository.

The group workspace is named by its UUID, never by a path, in the steward's machine setting: `steward.yaml` beside this
machine's workspace directory, wherever the kernel places that directory (`ENGINE_WORKSPACE_DIRECTORY`, else its
default). The path always comes from the kernel's machine workspace directory (`guideline:routing` § The Routing Tool).
A workspace that cannot be found is refused, never guessed at.

TODO(kernel-pin): the kernel is gaining a machine setting naming the group workspace, read by its configuration reader.
Once the pin includes it, this module reads that setting, and `workspace set-group` and `workspace show` pass through to
the kernel's command; the steward's own `steward.yaml` goes.

Effects: reads and writes the steward's machine setting and the machine workspace directory, and reads the named
workspace through git.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml
from convergence_engine_kernel.atomic_files import replace_atomically
from convergence_engine_kernel.errors import InvalidArgument, MalformedRecord
from convergence_engine_kernel.grants.workspaces import (
    WORKSPACE_IDENTITY_FILE,
    locate_workspace,
    parse_workspace_directory,
    read_workspace_directory,
    workspace_directory_file,
    workspace_identity_problems,
)
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.review.git import default_branch, file_at
from convergence_engine_kernel.yaml_loading import YAMLError, load_yaml

from steward_convergence_engine.registries import STEWARD_ROOT

MACHINE_SETTINGS_FILE = "steward.yaml"
MACHINE_GROUP_WORKSPACE_KEY = "group_workspace_uuid"
REQUEST_LOG_DIRECTORY = "request-log"
_MACHINE_SETTINGS_HEADER = (
    "# This machine's steward settings (steward-route workspace set-group); the group workspace is named by its UUID,\n"
    "# and its path is read from the machine workspace directory beside this file.\n"
)


class GroupWorkspaceUnresolved(InvalidArgument):
    """No group workspace is named, or the one named cannot be found on this machine: the steward does not route."""


@dataclass(frozen=True, slots=True)
class NamedGroupWorkspace:
    workspace_uuid: str
    named_by: str  # where the name was read: the environment, the machine setting or the lint configuration


def steward_settings_file() -> Path:
    """The steward's machine setting, beside the kernel's machine workspace directory."""
    return workspace_directory_file().parent / MACHINE_SETTINGS_FILE


def _yaml_mapping(path: Path) -> dict[str, object]:
    if not path.is_file():
        return {}
    try:
        loaded = load_yaml(path.read_text(encoding="utf-8"))
    except YAMLError as error:
        raise MalformedRecord(f"{path} does not parse: {str(error).splitlines()[0]}") from error
    if loaded is None:
        return {}
    if not isinstance(loaded, dict):
        raise MalformedRecord(f"{path} holds a mapping of settings")
    return loaded


def named_group_workspace() -> NamedGroupWorkspace:
    """The group workspace's UUID and the machine setting that names it."""
    settings_file = steward_settings_file()
    named, named_by = _yaml_mapping(settings_file).get(MACHINE_GROUP_WORKSPACE_KEY), str(settings_file)
    if not named:
        raise GroupWorkspaceUnresolved(
            "no group workspace is named, so the steward does not route: name it with `steward-route workspace set-group "
            "<its checkout or workspace_uuid>`"
        )
    if uuid_version(named) != 4:
        raise GroupWorkspaceUnresolved(f"the group workspace `{named}` named in {named_by} is not a workspace_uuid (a version 4 UUID)")
    return NamedGroupWorkspace(str(named), named_by)


def _require_outside_the_steward(workspace_uuid: str, root: Path, steward_root: Path = STEWARD_ROOT) -> None:
    """The steward writes nothing into its own repository: a group workspace there, or holding it, is refused."""
    if root.is_relative_to(steward_root) or steward_root.is_relative_to(root):
        raise GroupWorkspaceUnresolved(
            f"the group workspace {workspace_uuid} is at {root}, which is or holds the steward's own repository; "
            "the steward writes nothing there"
        )


def group_workspace_root(workspace_uuid: str) -> Path:
    """The named workspace's checkout on this machine, through the kernel's machine workspace directory."""
    located = locate_workspace(workspace_uuid, read_workspace_directory(workspace_directory_file()))
    if located.root is None:
        raise GroupWorkspaceUnresolved(f"the group workspace cannot be found: {located.unresolved}")
    root = located.root.resolve()
    _require_outside_the_steward(workspace_uuid, root)
    return root


def request_log_root() -> Path:
    """The request log's directory in the named group workspace's checkout on this machine."""
    return group_workspace_root(named_group_workspace().workspace_uuid) / REQUEST_LOG_DIRECTORY


def workspace_uuid_at(checkout: Path) -> str:
    """The workspace_uuid a checkout's identity file holds on its default branch."""
    branch = default_branch(checkout)
    if branch is None:
        raise InvalidArgument(f"{checkout} is not a git checkout with a default branch")
    text = file_at(checkout, branch, WORKSPACE_IDENTITY_FILE)
    try:
        identity = load_yaml(text) if text is not None else None
    except YAMLError as error:
        raise MalformedRecord(f"{WORKSPACE_IDENTITY_FILE} on {branch} does not parse: {str(error).splitlines()[0]}") from error
    if identity is None or workspace_identity_problems(identity):
        raise InvalidArgument(f"{checkout} holds no valid {WORKSPACE_IDENTITY_FILE} on its default branch ({branch})")
    return str(identity["workspace_uuid"])


def _leading_comments(text: str) -> str:
    lines = text.splitlines(keepends=True)
    first_content = next((index for index, line in enumerate(lines) if not line.startswith("#")), len(lines))
    return "".join(lines[:first_content])


def register_workspace(workspace_uuid: str, checkout: Path) -> bool:
    """List the workspace in the machine workspace directory; False when it is listed there already at that path.
    The file is rewritten one entry per line under its leading comments, and checked with the kernel's parser first."""
    directory_file = workspace_directory_file()
    listed = read_workspace_directory(directory_file)
    if listed.get(workspace_uuid) == checkout:
        return False
    if workspace_uuid in listed:
        raise InvalidArgument(f"workspace {workspace_uuid} is listed in {directory_file} at {listed[workspace_uuid]}, not {checkout}")
    header = _leading_comments(directory_file.read_text(encoding="utf-8")) if directory_file.is_file() else ""
    entries = [{"workspace_uuid": uuid, "path": str(path)} for uuid, path in [*listed.items(), (workspace_uuid, checkout)]]
    lines = "".join(f"  - {yaml.safe_dump(entry, default_flow_style=True, sort_keys=False, width=1_000)}" for entry in entries)
    text = f"{header}workspaces:\n{lines}"
    parse_workspace_directory(load_yaml(text), str(directory_file))
    replace_atomically(directory_file, text)
    return True


def set_group_workspace(workspace_uuid: str) -> Path:
    """Name the group workspace in the steward's machine setting. Returns the setting's file."""
    if uuid_version(workspace_uuid) != 4:
        raise InvalidArgument(f"`{workspace_uuid}` is not a workspace_uuid (a version 4 UUID)")
    directory_file = workspace_directory_file()
    listed = read_workspace_directory(directory_file)
    if workspace_uuid not in listed:
        raise GroupWorkspaceUnresolved(
            f"workspace {workspace_uuid} is not in this machine's workspace directory ({directory_file}): name it by its checkout"
        )
    _require_outside_the_steward(workspace_uuid, listed[workspace_uuid].resolve())
    settings_file = steward_settings_file()
    settings = dict(_yaml_mapping(settings_file)) | {MACHINE_GROUP_WORKSPACE_KEY: workspace_uuid}
    replace_atomically(settings_file, _MACHINE_SETTINGS_HEADER + yaml.safe_dump(settings, sort_keys=False))
    return settings_file
