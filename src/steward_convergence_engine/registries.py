"""Reading the steward's own vocabularies from its `registries/`, as the kernel reads its own.

The steward's tools run from its checkout, installed editable by `task install`, so the registries are read beside the
package's source.
"""

from functools import cache
from pathlib import Path

from convergence_engine_kernel.errors import KernelDataMissing, MalformedRecord
from convergence_engine_kernel.front_matter import split_front_matter
from convergence_engine_kernel.markdown import table_values

STEWARD_ROOT = Path(__file__).resolve().parents[2]


@cache
def read_steward_vocabulary(registry_slug: str) -> frozenset[str]:
    """The values `registries/{registry_slug}.md` lists in its first column."""
    path = STEWARD_ROOT / "registries" / f"{registry_slug}.md"
    if not path.is_file():
        raise KernelDataMissing(f"the steward's vocabulary registry:{registry_slug} is missing ({path})")
    values = table_values(split_front_matter(path.read_text(encoding="utf-8")).body)
    if not values:
        raise MalformedRecord(f"registry:{registry_slug} lists no values")
    return frozenset(values)
