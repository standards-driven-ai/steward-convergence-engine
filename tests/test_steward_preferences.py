"""The steward's options read through the kernel's group configuration reader."""

import os
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
import yaml
from convergence_engine_kernel.errors import MalformedRecord
from convergence_engine_kernel.grants.workspaces import WORKSPACE_DIRECTORY_VARIABLE, register_workspace
from convergence_engine_kernel.group_configuration.options import GROUP_CONFIGURATION_FILE
from convergence_engine_kernel.group_configuration.settings import GroupConfiguration
from convergence_engine_kernel.machine_settings import set_group_workspace

from steward_convergence_engine.configuration.preferences import (
    COMPACT_WITHOUT_SAVING,
    MANUAL_COMPACTION,
    PULL_REQUESTS_MERGED_BY,
    REFUSE,
    REVIEW_CHANGES_AND_ASSUMPTIONS,
    SAVE_THEN_COMPACT,
    SHARE_RESTATED_ASKS,
    manual_compaction_in,
    options_with_the_stewards,
    pull_requests_merged_by_in,
    read_steward_preferences,
    review_changes_and_assumptions_in,
    share_restated_asks_in,
)

STEWARD_ROOT = Path(__file__).resolve().parents[1]
MEMBER = "4f1c2a9e-0000-4000-8000-000000000001"
WORKSPACE = "4f1c2a9e-0000-4000-8000-00000000beef"


@pytest.fixture(autouse=True)
def machine_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """This machine's workspace directory and kernel machine settings, kept inside the test; git as outside any hook."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.org")
    directory = tmp_path / "configuration" / "workspaces.yaml"
    monkeypatch.setenv(WORKSPACE_DIRECTORY_VARIABLE, str(directory))
    return directory


def group_workspace_with(tmp_path: Path, group_configuration: Mapping[str, Any]) -> Path:
    """A group workspace checkout whose default branch holds its identity and the group configuration."""
    root = tmp_path / "group-workspace"
    root.mkdir()
    identity = {"workspace_uuid": WORKSPACE, "workspace_slug": "group-workspace", "workspace_name": "A group workspace"}
    (root / "workspace.yaml").write_text(yaml.safe_dump(identity, sort_keys=False), encoding="utf-8")
    (root / GROUP_CONFIGURATION_FILE).write_text(yaml.safe_dump(dict(group_configuration)), encoding="utf-8")
    for arguments in (("init", "-q", "-b", "main"), ("add", "."), ("commit", "-q", "-m", "group")):
        subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True)
    return root


def configuration(files: Mapping[str, Mapping[str, Any]]) -> GroupConfiguration:
    return GroupConfiguration(options_with_the_stewards(STEWARD_ROOT), lambda relative: files.get(relative))


def test_the_stewards_options_join_the_kernels_with_their_registered_defaults() -> None:
    options = options_with_the_stewards(STEWARD_ROOT)
    assert REVIEW_CHANGES_AND_ASSUMPTIONS in options
    assert options[REVIEW_CHANGES_AND_ASSUMPTIONS].default is True
    assert options[REVIEW_CHANGES_AND_ASSUMPTIONS].tier == options["set_at_initialization.ratification"].tier


def test_sharing_restated_asks_is_a_first_tier_option_off_by_default() -> None:
    options = options_with_the_stewards(STEWARD_ROOT)
    assert options[SHARE_RESTATED_ASKS].default is False
    assert options[SHARE_RESTATED_ASKS].tier == options["set_at_initialization.ratification"].tier
    assert share_restated_asks_in(configuration({}), None) is False


def test_a_configuration_setting_sharing_is_accepted_and_a_member_may_differ_from_the_group() -> None:
    member_settings = {"engines": {"steward": {"set_at_initialization": {"share_restated_asks": False}}}}
    group = {"engines": {"steward": {"set_at_initialization": {"share_restated_asks": True}}}, "members": {MEMBER: member_settings}}
    files = {GROUP_CONFIGURATION_FILE: group}
    assert share_restated_asks_in(configuration(files), None) is True
    assert share_restated_asks_in(configuration(files), MEMBER) is False


def test_who_merges_is_an_other_tier_option_the_maintainer_by_default() -> None:
    options = options_with_the_stewards(STEWARD_ROOT)
    assert (options[PULL_REQUESTS_MERGED_BY].tier, options[PULL_REQUESTS_MERGED_BY].values) == ("other", ("maintainer", "steward"))
    assert pull_requests_merged_by_in(configuration({}), None) == "maintainer"
    files = {GROUP_CONFIGURATION_FILE: {"engines": {"steward": {"other": {"pull_requests_merged_by": "steward"}}}}}
    assert pull_requests_merged_by_in(configuration(files), None) == "steward"
    assert pull_requests_merged_by_in(configuration(files), MEMBER) == "steward"
    with pytest.raises(MalformedRecord):
        configuration({GROUP_CONFIGURATION_FILE: {"engines": {"steward": {"other": {"pull_requests_merged_by": "anyone"}}}}})


def test_a_manual_compaction_refuses_by_default_and_a_members_own_value_wins_for_that_member() -> None:
    options = options_with_the_stewards(STEWARD_ROOT)
    assert options[MANUAL_COMPACTION].tier == "other"
    assert set(options[MANUAL_COMPACTION].values) == {REFUSE, SAVE_THEN_COMPACT, COMPACT_WITHOUT_SAVING}
    assert manual_compaction_in(configuration({}), None) == REFUSE
    group = {"engines": {"steward": {"other": {"manual_compaction": SAVE_THEN_COMPACT}}}}
    assert manual_compaction_in(configuration({GROUP_CONFIGURATION_FILE: group}), MEMBER) == SAVE_THEN_COMPACT
    own = {"engines": {"steward": {"other": {"manual_compaction": COMPACT_WITHOUT_SAVING}}}}
    members = {GROUP_CONFIGURATION_FILE: {**group, "members": {MEMBER: own}}}
    assert manual_compaction_in(configuration(members), MEMBER) == COMPACT_WITHOUT_SAVING
    assert manual_compaction_in(configuration(members), None) == SAVE_THEN_COMPACT
    with pytest.raises(MalformedRecord):
        configuration({GROUP_CONFIGURATION_FILE: {"engines": {"steward": {"other": {"manual_compaction": "never"}}}}})


def test_a_members_own_setting_of_who_merges_is_refused_as_the_groups_alone() -> None:
    member_settings = {"engines": {"steward": {"other": {"pull_requests_merged_by": "maintainer"}}}}
    files = {GROUP_CONFIGURATION_FILE: {"members": {MEMBER: member_settings}}}
    with pytest.raises(MalformedRecord, match=f"is the group's alone; .*members.{MEMBER} must not set it"):
        pull_requests_merged_by_in(configuration(files), MEMBER)
    assert pull_requests_merged_by_in(configuration(files), "4f1c2a9e-0000-4000-8000-000000000002") == "maintainer"


def test_the_retired_restate_requests_key_is_refused() -> None:
    files = {GROUP_CONFIGURATION_FILE: {"engines": {"steward": {"set_at_initialization": {"restate_requests": False}}}}}
    with pytest.raises(MalformedRecord):
        configuration(files)


def test_with_nothing_set_reviewing_is_on() -> None:
    assert review_changes_and_assumptions_in(configuration({}), None) is True


def test_the_group_setting_and_then_a_members_own_decide() -> None:
    steward_settings = {"set_at_initialization": {"review_changes_and_assumptions": False}}
    member_settings = {"engines": {"steward": {"set_at_initialization": {"review_changes_and_assumptions": True}}}}
    files = {GROUP_CONFIGURATION_FILE: {"engines": {"steward": steward_settings}, "members": {MEMBER: member_settings}}}
    assert review_changes_and_assumptions_in(configuration(files), None) is False
    assert review_changes_and_assumptions_in(configuration(files), MEMBER) is True


def test_a_value_outside_the_registry_is_refused() -> None:
    files = {GROUP_CONFIGURATION_FILE: {"engines": {"steward": {"set_at_initialization": {"review_changes_and_assumptions": "sometimes"}}}}}
    with pytest.raises(MalformedRecord):
        configuration(files)


def test_from_the_steward_checkout_the_preferences_are_read_from_this_machines_group_workspace(tmp_path: Path) -> None:
    steward = {
        "set_at_initialization": {"review_changes_and_assumptions": False, "share_restated_asks": True},
        "other": {"pull_requests_merged_by": "steward"},
    }
    root = group_workspace_with(tmp_path, {"engines": {"steward": steward}})
    register_workspace(WORKSPACE, root)
    set_group_workspace(WORKSPACE)
    preferences = read_steward_preferences(STEWARD_ROOT)
    assert (preferences.review_changes_and_assumptions, preferences.share_restated_asks, preferences.unresolved) == (False, True, None)
    assert preferences.pull_requests_merged_by == "steward"


def test_a_machine_naming_no_group_workspace_gives_the_defaults_and_the_command_to_run() -> None:
    preferences = read_steward_preferences(STEWARD_ROOT)
    assert (preferences.review_changes_and_assumptions, preferences.share_restated_asks) == (True, False)
    assert preferences.pull_requests_merged_by == "maintainer"
    assert preferences.manual_compaction == REFUSE
    assert preferences.unresolved is not None and "engine-config machine set-group-workspace" in preferences.unresolved


def test_an_unreadable_group_workspace_falls_back_to_the_defaults_and_says_why(tmp_path: Path) -> None:
    (tmp_path / ".engine-lint.yaml").write_text(
        "members_and_grants_workspace_uuid: 00000000-0000-4000-8000-00000000dead\n", encoding="utf-8"
    )
    (tmp_path / "registries").mkdir()
    (tmp_path / "registries" / "steward-configuration-options.md").write_text(
        (STEWARD_ROOT / "registries" / "steward-configuration-options.md").read_text(encoding="utf-8"), encoding="utf-8"
    )
    preferences = read_steward_preferences(tmp_path)
    assert (preferences.review_changes_and_assumptions, preferences.share_restated_asks) == (True, False)
    assert preferences.unresolved
