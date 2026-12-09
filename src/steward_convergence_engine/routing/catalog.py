"""The engines a steward may route to and the result kinds each produces, as this machine's engine catalog holds them.

Effects: reads the kernel's catalog cache (`engine-catalog`); every fact is the engine's own manifest, copied by the
kernel. An engine reaches the cache through `engine-catalog read-engine` or `engine-catalog fetch`.
"""

import sqlite3
from dataclasses import dataclass

from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.errors import InvalidArgument

RESULT_KIND = "result-kind"


@dataclass(frozen=True, slots=True)
class RoutableEngine:
    engine_slug: str
    engine_name: str
    repository: str  # a local checkout's path or a git URL, as the catalog names it
    commit: str
    produced_result_kinds: tuple[str, ...]


def routable_engines(conn: sqlite3.Connection) -> list[RoutableEngine]:
    """Every catalogued engine, each from its newest source, with the result kinds its manifest lists."""
    kinds: dict[str, list[str]] = {}
    for hit in cache.find(conn, []):
        if hit.provided_kind == RESULT_KIND and isinstance(hit.provider, cache.CachedEngine):
            kinds.setdefault(hit.provider.engine_uuid, []).append(hit.name)
    return [
        RoutableEngine(
            engine.engine_slug, engine.engine_name, engine.repository, engine.commit, tuple(sorted(kinds.get(engine.engine_uuid, [])))
        )
        for engine in cache.latest_engines(conn)
    ]


def engines_producing(engines: list[RoutableEngine], result_kind: str) -> list[RoutableEngine]:
    """The engines whose manifest lists the result kind."""
    return [engine for engine in engines if result_kind in engine.produced_result_kinds]


def require_catalogued(engines: list[RoutableEngine], engine: str) -> RoutableEngine:
    """The catalogued engine with the slug; refused, naming the catalogued engines, when there is none."""
    found = next((candidate for candidate in engines if candidate.engine_slug == engine), None)
    if found is None:
        named = ", ".join(candidate.engine_slug for candidate in engines) or "none"
        raise InvalidArgument(f"engine `{engine}` is not in this machine's engine catalog (catalogued: {named})")
    return found
