"""The steward's options read through the kernel's group configuration reader."""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from convergence_engine_kernel.errors import MalformedRecord
from convergence_engine_kernel.group_configuration.options import GROUP_CONFIGURATION_FILE
from convergence_engine_kernel.group_configuration.settings import GroupConfiguration

from steward_convergence_engine.configuration.preferences import (
    REVIEW_CHANGES_AND_ASSUMPTIONS,
    SHARE_RESTATED_ASKS,
    options_with_the_stewards,
    read_steward_preferences,
    review_changes_and_assumptions_in,
    share_restated_asks_in,
)

STEWARD_ROOT = Path(__file__).resolve().parents[1]
MEMBER = "4f1c2a9e-0000-4000-8000-000000000001"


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
