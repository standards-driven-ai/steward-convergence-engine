"""Where the request log is: in the group workspace named when the steward was brought online.

The group workspace is named by its UUID, never by a path, in the steward's machine setting: `steward.yaml` beside this
machine's workspace directory, wherever the kernel places that directory (`ENGINE_WORKSPACE_DIRECTORY`, else its
default). `STEWARD_GROUP_WORKSPACE_UUID` overrides it for one session; with neither, `members_and_grants_workspace_uuid`
in the steward checkout's `.engine-lint.yaml` names it. The path always comes from the kernel's machine workspace
directory (`guideline:routing` § The Routing Tool). A workspace that cannot be found is refused, never guessed at.

Effects: reads and writes the steward's machine setting and the machine workspace directory, reads the steward
checkout's lint configuration and the environment, and reads the named workspace through git.
"""

from collections.abc import Mapping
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
from convergence_engine_kernel.lint.config import CONFIG_FILE
from convergence_engine_kernel.review.git import default_branch, file_at
from convergence_engine_kernel.yaml_loading import YAMLError, load_yaml

GROUP_WORKSPACE_VARIABLE = "STEWARD_GROUP_WORKSPACE_UUID"
LINT_WORKSPACE_KEY = "members_and_grants_workspace_uuid"
MACHINE_SETTINGS_FILE = "steward.yaml"
MACHINE_GROUP_WORKSPACE_KEY = "group_workspace_uuid"
REQUEST_LOG_DIRECTORY = "request-log"
_MACHINE_SETTINGS_HEADER = (
    "# This machine's steward settings (steward-route workspace set-group); the group workspace is named by its UUID,\n"
    "# and its path is read from the machine workspace directory beside this file.\n"
)


class GroupWorkspaceUnnamed(InvalidArgument):
    """No group workspace is named, or the one named cannot be found on this machine: the steward does not route."""


@dataclass(frozen=True, slots=True)
class NamedGroupWorkspace:
    workspace_uuid: str
    named_by: str  # where the name was read: the environment, the machine setting or the lint configuration


def steward_settings_file() -> Path:
    """The steward's machine setting, beside the kernel's machine workspace directory."""
    return workspace_directory_file().parent / MACHINE_SETTINGS_FILE


def _yaml_mapping(path: Path) -> Mapping[str, object]:
    if not path.is_file():
        return {}
    try:
        loaded = load_yaml(path.read_text(encoding="utf-8"))
    except YAMLError as error:
        raise MalformedRecord(f"{path} does not parse: {str(error).splitlines()[0]}") from error
    return loaded if isinstance(loaded, dict) else {}


def named_group_workspace(steward_root: Path, environment: Mapping[str, str]) -> NamedGroupWorkspace:
    """The group workspace's UUID and where it was named: the environment's override, the machine setting, then the
    steward checkout's lint configuration."""
    settings_file = steward_settings_file()
    candidates = (
        (environment.get(GROUP_WORKSPACE_VARIABLE), GROUP_WORKSPACE_VARIABLE),
        (_yaml_mapping(settings_file).get(MACHINE_GROUP_WORKSPACE_KEY), str(settings_file)),
        (_yaml_mapping(steward_root / CONFIG_FILE).get(LINT_WORKSPACE_KEY), CONFIG_FILE),
    )
    named, named_by = next(((value, source) for value, source in candidates if value), (None, ""))
    if not named:
        raise GroupWorkspaceUnnamed(
            "no group workspace is named, so the steward does not route: name it with `steward-route workspace set-group "
            "<its checkout or workspace_uuid>`"
        )
    if uuid_version(named) != 4:
        raise GroupWorkspaceUnnamed(f"the group workspace `{named}` named in {named_by} is not a workspace_uuid (a version 4 UUID)")
    return NamedGroupWorkspace(str(named), named_by)


def group_workspace_root(workspace_uuid: str) -> Path:
    """The named workspace's checkout on this machine, through the kernel's machine workspace directory."""
    located = locate_workspace(workspace_uuid, read_workspace_directory(workspace_directory_file()))
    if located.root is None:
        raise GroupWorkspaceUnnamed(f"the group workspace cannot be found: {located.unresolved}")
    return located.root


def request_log_root(steward_root: Path, environment: Mapping[str, str]) -> Path:
    """The request log's directory in the named group workspace's checkout on this machine."""
    return group_workspace_root(named_group_workspace(steward_root, environment).workspace_uuid) / REQUEST_LOG_DIRECTORY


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
    if workspace_uuid not in read_workspace_directory(directory_file):
        raise GroupWorkspaceUnnamed(
            f"workspace {workspace_uuid} is not in this machine's workspace directory ({directory_file}): name it by its checkout"
        )
    settings_file = steward_settings_file()
    settings = dict(_yaml_mapping(settings_file)) | {MACHINE_GROUP_WORKSPACE_KEY: workspace_uuid}
    replace_atomically(settings_file, _MACHINE_SETTINGS_HEADER + yaml.safe_dump(settings, sort_keys=False))
    return settings_file
