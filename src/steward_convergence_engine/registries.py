"""Reading the steward's own registries, `registries/{slug}.md` in its checkout, as the kernel reads its own.

Effects: reads files under the steward's checkout.
"""

from functools import cache
from pathlib import Path

from convergence_engine_kernel.errors import KernelDataMissing, MalformedRecord
from convergence_engine_kernel.front_matter import split_front_matter
from convergence_engine_kernel.markdown import table_values

from steward_convergence_engine.steward_root import STEWARD_ROOT

REGISTRIES_DIRECTORY = "registries"


def steward_registry_path(registry_slug: str, steward_root: Path = STEWARD_ROOT) -> Path:
    """Where the steward's registry with this slug is."""
    return steward_root / REGISTRIES_DIRECTORY / f"{registry_slug}.md"


@cache
def read_steward_vocabulary(registry_slug: str, steward_root: Path = STEWARD_ROOT) -> frozenset[str]:
    """The values the registry lists in its first column; refused when the registry is missing or lists none."""
    path = steward_registry_path(registry_slug, steward_root)
    if not path.is_file():
        raise KernelDataMissing(f"the steward's vocabulary registry:{registry_slug} is missing ({path})")
    values = table_values(split_front_matter(path.read_text(encoding="utf-8")).body)
    if not values:
        raise MalformedRecord(f"registry:{registry_slug} lists no values")
    return frozenset(values)
