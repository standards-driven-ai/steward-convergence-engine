"""Writing a member's own value of a steward option into the group's `group-configuration.yaml`.

The file is the group workspace's (the kernel's `guideline:configuration` § Group Configuration); a member's own values
sit under `members.{member_uuid}`. The steward writes it in its worktree for the request, on the request's side branch,
and commits it there like its operational records, so it reaches the default branch with the request's group-workspace
pull request (`guideline:reception-and-the-request-log` § The Request Log). The kernel's reader reads it from there.

Effects: reads and writes the file in the worktree, and commits it.
"""

from collections.abc import Mapping
from pathlib import Path

import yaml
from convergence_engine_kernel.atomic_files import replace_atomically
from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.group_configuration.options import GROUP_CONFIGURATION_FILE, Option
from convergence_engine_kernel.group_configuration.settings import group_configuration_problems
from convergence_engine_kernel.group_configuration.setup import parse_answer, with_answers
from convergence_engine_kernel.yaml_loading import load_yaml

from steward_convergence_engine.record_commits import CommitRecords


def write_member_setting(
    worktree: Path, member_uuid: str, key: str, answer: str, options: Mapping[str, Option], commit: CommitRecords
) -> Path:
    """Set `key` to `answer` for the member in the worktree's `group-configuration.yaml`, and commit it. An answer
    that is not one of the option's values, or a file the result would make invalid, is refused and nothing is written."""
    if key not in options:
        raise InvalidArgument(f"`{key}` is no option of the group's configuration")
    value = parse_answer(options[key], answer)
    path = worktree / GROUP_CONFIGURATION_FILE
    raw = load_yaml(path.read_text(encoding="utf-8")) if path.is_file() else None
    configuration = with_answers(raw, {key: value}, member_uuid)
    problems = group_configuration_problems(configuration, options, GROUP_CONFIGURATION_FILE, at_root=True)
    if problems:
        raise InvalidArgument("; ".join(problem.message for problem in problems))
    replace_atomically(path, yaml.safe_dump(configuration, sort_keys=False, allow_unicode=True))
    commit([path], f"Member {member_uuid} sets {key}: {answer}")
    return path
