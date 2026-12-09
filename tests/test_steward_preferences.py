"""The steward's options read through the kernel's group configuration reader."""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from convergence_engine_kernel.errors import MalformedRecord
from convergence_engine_kernel.group_configuration.options import GROUP_CONFIGURATION_FILE
from convergence_engine_kernel.group_configuration.settings import GroupConfiguration

from steward_convergence_engine.configuration.preferences import (
    RESTATE_REQUESTS,
    REVIEW_CHANGES_AND_ASSUMPTIONS,
    options_with_the_stewards,
    preferences_in,
    read_steward_preferences,
)

STEWARD_ROOT = Path(__file__).resolve().parents[1]
MEMBER = "4f1c2a9e-0000-4000-8000-000000000001"


def configuration(files: Mapping[str, Mapping[str, Any]]) -> GroupConfiguration:
    return GroupConfiguration(options_with_the_stewards(STEWARD_ROOT), lambda relative: files.get(relative))


def test_the_stewards_options_join_the_kernels_with_their_registered_defaults() -> None:
    options = options_with_the_stewards(STEWARD_ROOT)
    assert {REVIEW_CHANGES_AND_ASSUMPTIONS, RESTATE_REQUESTS} <= set(options)
    assert options[REVIEW_CHANGES_AND_ASSUMPTIONS].default is True
    assert options[RESTATE_REQUESTS].tier == options["set_at_initialization.ratification"].tier


def test_with_nothing_set_both_preferences_are_on() -> None:
    assert preferences_in(configuration({}), None) == (True, True)


def test_the_group_setting_and_then_a_members_own_decide() -> None:
    steward_settings = {"set_at_initialization": {"review_changes_and_assumptions": False}}
    member_settings = {
        "engines": {"steward": {"set_at_initialization": {"review_changes_and_assumptions": True, "restate_requests": False}}}
    }
    files = {GROUP_CONFIGURATION_FILE: {"engines": {"steward": steward_settings}, "members": {MEMBER: member_settings}}}
    assert preferences_in(configuration(files), None) == (False, True)
    assert preferences_in(configuration(files), MEMBER) == (True, False)


def test_a_value_outside_the_registry_is_refused() -> None:
    files = {GROUP_CONFIGURATION_FILE: {"engines": {"steward": {"set_at_initialization": {"restate_requests": "sometimes"}}}}}
    with pytest.raises(MalformedRecord):
        configuration(files)


def test_an_unreadable_group_workspace_falls_back_to_the_defaults_and_says_why(tmp_path: Path) -> None:
    (tmp_path / ".engine-lint.yaml").write_text(
        "members_and_grants_workspace_uuid: 00000000-0000-4000-8000-00000000dead\n", encoding="utf-8"
    )
    (tmp_path / "registries").mkdir()
    (tmp_path / "registries" / "steward-configuration-options.md").write_text(
        (STEWARD_ROOT / "registries" / "steward-configuration-options.md").read_text(encoding="utf-8"), encoding="utf-8"
    )
    preferences = read_steward_preferences(tmp_path)
    assert (preferences.review_changes_and_assumptions, preferences.restate_requests) == (True, True)
    assert preferences.unresolved
