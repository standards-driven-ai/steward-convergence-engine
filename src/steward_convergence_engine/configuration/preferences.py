"""The steward's own options of the group's `group-configuration.yaml`, read with the kernel's reader.

The options are described once, in `registry:steward-configuration-options`, and sit under `engines.steward` in the file;
the kernel resolves each (a member's own setting, then the group's, then the registry's default) and validates the file
against the kernel's options and these together (the kernel's `guideline:configuration` § Group Configuration).
"""

from dataclasses import dataclass
from pathlib import Path

from convergence_engine_kernel.errors import MalformedRecord
from convergence_engine_kernel.group_configuration.options import Option, parse_options
from convergence_engine_kernel.group_configuration.reading import TIERS_REGISTRY, kernel_options, read_group_settings
from convergence_engine_kernel.group_configuration.settings import GroupConfiguration
from convergence_engine_kernel.kernel_data import read_vocabulary

from steward_convergence_engine.registries import steward_registry_path

STEWARD_SLUG = "steward"
OPTIONS_REGISTRY = "steward-configuration-options"
REVIEW_CHANGES_AND_ASSUMPTIONS = f"engines.{STEWARD_SLUG}.set_at_initialization.review_changes_and_assumptions"
SHARE_RESTATED_ASKS = f"engines.{STEWARD_SLUG}.set_at_initialization.share_restated_asks"
PULL_REQUESTS_MERGED_BY = f"engines.{STEWARD_SLUG}.other.pull_requests_merged_by"
MANUAL_COMPACTION = f"engines.{STEWARD_SLUG}.other.manual_compaction"
# MANUAL_COMPACTION's values, as its registry row lists them.
REFUSE = "refuse"
SAVE_THEN_COMPACT = "save-then-compact"
COMPACT_WITHOUT_SAVING = "compact-without-saving"


@dataclass(frozen=True)
class StewardPreferences:
    review_changes_and_assumptions: bool
    share_restated_asks: bool  # sharing never holds routing
    pull_requests_merged_by: str  # a value of its registry row, the group's alone
    manual_compaction: str  # a value of its registry row, the member's own when they set one
    unresolved: str | None  # why the group workspace could not be read; the defaults then apply


def steward_options(registry_text: str, tiers: frozenset[str]) -> dict[str, Option]:
    """The steward's options, keyed `engines.steward.…`, from its registry's text."""
    return parse_options(registry_text, tiers, STEWARD_SLUG)


def options_with_the_stewards(steward_root: Path) -> dict[str, Option]:
    """The kernel's options and the steward's, the set a group configuration is checked and read against."""
    registry_text = steward_registry_path(OPTIONS_REGISTRY, steward_root).read_text(encoding="utf-8")
    return kernel_options() | steward_options(registry_text, read_vocabulary(TIERS_REGISTRY))


def review_changes_and_assumptions_in(configuration: GroupConfiguration, member_uuid: str | None) -> bool:
    """Whether the member, or the group alone when None, reviews each Change and Assumption."""
    return configuration.setting(REVIEW_CHANGES_AND_ASSUMPTIONS, member_uuid).value is True


def share_restated_asks_in(configuration: GroupConfiguration, member_uuid: str | None) -> bool:
    """Whether the steward shares each ask's restatement with the member, or with the group alone when None, as it routes."""
    return configuration.setting(SHARE_RESTATED_ASKS, member_uuid).value is True


def pull_requests_merged_by_in(configuration: GroupConfiguration, member_uuid: str | None) -> str:
    """Who merges a request's pull requests, the request log's among them. It affects the whole group, so it is the
    group's alone: a member's own setting of it is refused (the kernel's `backlog:group-and-personal-settings`)."""
    resolved = configuration.setting(PULL_REQUESTS_MERGED_BY, member_uuid)
    if resolved.defined_in != configuration.setting(PULL_REQUESTS_MERGED_BY, None).defined_in:
        raise MalformedRecord(f"`{PULL_REQUESTS_MERGED_BY}` is the group's alone; {resolved.defined_in} must not set it")
    return str(resolved.value)


def manual_compaction_in(configuration: GroupConfiguration, member_uuid: str | None) -> str:
    """What a manual compaction does first for the member, or for the group alone when None (`guideline:threads`
    § Before Compaction): the member's own value, else the group's, else the default."""
    return str(configuration.setting(MANUAL_COMPACTION, member_uuid).value)


def read_steward_preferences(steward_root: Path, member_uuid: str | None = None) -> StewardPreferences:
    """The member's review preferences, as the group workspace's default branch holds them."""
    settings = read_group_settings(steward_root, options_with_the_stewards(steward_root))
    review = review_changes_and_assumptions_in(settings.configuration, member_uuid)
    share = share_restated_asks_in(settings.configuration, member_uuid)
    merged_by = pull_requests_merged_by_in(settings.configuration, member_uuid)
    manual_compaction = manual_compaction_in(settings.configuration, member_uuid)
    return StewardPreferences(review, share, merged_by, manual_compaction, settings.unresolved)
