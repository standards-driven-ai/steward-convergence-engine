"""The engines a steward may route to, the result kinds each produces and the bounds it states, as this machine's engine
catalog holds them.

Effects: reads the kernel's catalog cache (`engine-catalog`) through its public readers; every fact is the engine's own
manifest, copied by the kernel. An engine reaches the cache through `engine-catalog read-engine` or `engine-catalog fetch`.
"""

import sqlite3
from dataclasses import dataclass

from convergence_engine_kernel.discovery import cache
from convergence_engine_kernel.engine_bounds import Bound
from convergence_engine_kernel.errors import InvalidArgument


@dataclass(frozen=True, slots=True)
class RoutableEngine:
    engine_slug: str
    engine_name: str
    repository: str  # a local checkout's path or a git URL, as the catalog names it
    commit: str
    produced_result_kinds: tuple[str, ...]
    bounds: tuple[Bound, ...]  # what the engine will not do; a misroute may name the bound it crossed


def routable_engines(conn: sqlite3.Connection) -> list[RoutableEngine]:
    """Every catalogued engine, each from its newest source, with the result kinds and bounds its manifest states."""
    scopes = {scope.engine_uuid: scope for scope in cache.latest_engine_scopes(conn)}
    return [
        RoutableEngine(
            engine.engine_slug,
            engine.engine_name,
            engine.repository,
            engine.commit,
            scopes[engine.engine_uuid].produced_result_kinds,
            scopes[engine.engine_uuid].bounds,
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
