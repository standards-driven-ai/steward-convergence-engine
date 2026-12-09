"""The steward's checkout: where its own registries are, and the repository the steward never writes a group's records into.

The steward's tools run from its checkout, installed editable by `task install`, so the root is found from the package's
source.
"""

from pathlib import Path

STEWARD_ROOT = Path(__file__).resolve().parents[2]
