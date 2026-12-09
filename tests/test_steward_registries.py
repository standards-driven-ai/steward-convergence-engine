"""Reading the steward's own registries: the values listed, and a registry that is missing or lists none."""

from pathlib import Path

import pytest
from convergence_engine_kernel.errors import KernelDataMissing, MalformedRecord

from steward_convergence_engine.registries import read_steward_vocabulary, steward_registry_path
from steward_convergence_engine.steward_root import STEWARD_ROOT

FRONT_MATTER = '---\nregistry_slug: colours\ntitle: "Colours"\n---\n\n# Colours\n\n'


def registry(root: Path, body: str) -> Path:
    path = steward_registry_path("colours", root)
    path.parent.mkdir(parents=True)
    path.write_text(FRONT_MATTER + body, encoding="utf-8")
    return root


def test_the_first_column_values_are_read(tmp_path: Path) -> None:
    root = registry(tmp_path, "| Value | Meaning |\n| --- | --- |\n| `red` | Red |\n| `blue` | Blue |\n")
    assert read_steward_vocabulary("colours", root) == {"red", "blue"}


def test_a_missing_registry_is_refused_naming_it(tmp_path: Path) -> None:
    with pytest.raises(KernelDataMissing, match="registry:colours is missing"):
        read_steward_vocabulary("colours", tmp_path)


def test_a_registry_listing_no_values_is_refused(tmp_path: Path) -> None:
    root = registry(tmp_path, "No table here.\n")
    with pytest.raises(MalformedRecord, match="registry:colours lists no values"):
        read_steward_vocabulary("colours", root)


def test_the_stewards_own_registries_are_read_from_its_checkout() -> None:
    assert steward_registry_path("request-log-event-kinds") == STEWARD_ROOT / "registries" / "request-log-event-kinds.md"
    assert "routing-decision" in read_steward_vocabulary("request-log-event-kinds")
