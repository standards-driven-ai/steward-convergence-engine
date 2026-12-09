"""The steward's own options of the group's `group-configuration.yaml`, read with the kernel's reader.

The options are described once, in `registry:steward-configuration-options`, and sit under `engines.steward` in the file;
the kernel resolves each (a member's own setting, then the group's, then the registry's default) and validates the file
against the kernel's options and these together (the kernel's `guideline:configuration` § Group Configuration).
"""

from dataclasses import dataclass
from pathlib import Path

from convergence_engine_kernel.group_configuration.options import Option, parse_options
from convergence_engine_kernel.group_configuration.reading import TIERS_REGISTRY, kernel_options, read_group_settings
from convergence_engine_kernel.group_configuration.settings import GroupConfiguration
from convergence_engine_kernel.kernel_data import read_vocabulary

STEWARD_SLUG = "steward"
OPTIONS_REGISTRY = Path("registries") / "steward-configuration-options.md"
REVIEW_CHANGES_AND_ASSUMPTIONS = f"engines.{STEWARD_SLUG}.set_at_initialization.review_changes_and_assumptions"
RESTATE_REQUESTS = f"engines.{STEWARD_SLUG}.set_at_initialization.restate_requests"


@dataclass(frozen=True)
class StewardPreferences:
    review_changes_and_assumptions: bool
    restate_requests: bool
    unresolved: str | None  # why the group workspace could not be read; the defaults then apply


def steward_options(registry_text: str, tiers: frozenset[str]) -> dict[str, Option]:
    """The steward's options, keyed `engines.steward.…`, from its registry's text."""
    return parse_options(registry_text, tiers, STEWARD_SLUG)


def options_with_the_stewards(steward_root: Path) -> dict[str, Option]:
    """The kernel's options and the steward's, the set a group configuration is checked and read against."""
    registry_text = (steward_root / OPTIONS_REGISTRY).read_text(encoding="utf-8")
    return kernel_options() | steward_options(registry_text, read_vocabulary(TIERS_REGISTRY))


def preferences_in(configuration: GroupConfiguration, member_uuid: str | None) -> tuple[bool, bool]:
    """(review_changes_and_assumptions, restate_requests) for the member, or for the group alone when None."""
    review = configuration.setting(REVIEW_CHANGES_AND_ASSUMPTIONS, member_uuid).value
    restate = configuration.setting(RESTATE_REQUESTS, member_uuid).value
    return review is True, restate is True


def read_steward_preferences(steward_root: Path, member_uuid: str | None = None) -> StewardPreferences:
    """The member's review preferences, as the group workspace's default branch holds them."""
    settings = read_group_settings(steward_root, options_with_the_stewards(steward_root))
    review, restate = preferences_in(settings.configuration, member_uuid)
    return StewardPreferences(review, restate, settings.unresolved)
