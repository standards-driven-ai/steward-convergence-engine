"""The steward's routing use-cases: open a request, record a routing decision or an ask no engine produces, and record
a correction. The steward session decides; these check the decision against the catalog and the log, record it and
commit it (`guideline:routing` § The Routing Tool; the command contract: `pattern:steward-route-commands`).
"""

import datetime
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from convergence_engine_kernel.errors import InvalidArgument

from steward_convergence_engine.identifiers import require_ask_identifier, require_member_uuid, require_request_uuid, require_session_uuid
from steward_convergence_engine.record_commits import CommitRecords
from steward_convergence_engine.routing.catalog import RoutableEngine, engines_producing, require_catalogued
from steward_convergence_engine.routing.request_log import (
    REQUEST_OPENED,
    ROUTING_CORRECTION,
    ROUTING_DECISION,
    UNPRODUCED_KIND,
    add_event,
    read_events,
)


class NoEngineProducesKind(InvalidArgument):
    """No catalogued engine produces the result kind: the ask is recorded as unproduced and brought to the member."""


@dataclass(frozen=True, slots=True)
class RoutingLog:
    log_root: Path  # the request log in the group workspace
    session_uuid: str  # the steward session writing, as steward-route open minted it
    host_uuid: str  # the machine writing: the kernel's machine setting
    now: Callable[[], datetime.datetime]
    mint: Callable[[], str]  # a time-ordered UUID
    commit: CommitRecords  # commits each event as it is written


@dataclass(frozen=True, slots=True)
class SecondClassification:
    result_kind: str
    classifier: str  # what produced it, such as a closed-question service


def _utc(moment: datetime.datetime) -> str:
    return moment.astimezone(datetime.UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def _text(name: str, value: str) -> str:
    if not value.strip():
        raise InvalidArgument(f"{name} is empty")
    return value.strip()


def require_steward_session(log: RoutingLog) -> str:
    return require_session_uuid(log.session_uuid)


def write_event(log: RoutingLog, request: str, fields: dict[str, Any]) -> str:
    """Write one event, stamped with the session, the host and the time, and commit it. Returns its event UUID."""
    stamp = {"session_uuid": log.session_uuid, "host_uuid": log.host_uuid, "occurred_at": _utc(log.now())}
    event = {"event_uuid": log.mint(), **fields, **stamp}
    path = add_event(log.log_root, request, event)
    log.commit([path], f"Request log: {event['event_kind']} for request {request}")
    return str(event["event_uuid"])


def require_opened_request(log: RoutingLog, request: str) -> list[dict[str, Any]]:
    events = [event.fields for event in read_events(log.log_root, request)]
    if not any(fields["event_kind"] == REQUEST_OPENED for fields in events):
        raise InvalidArgument(f"request {request} was never opened in this request log; open it first")
    return events


def _producers(engines: list[RoutableEngine], result_kind: str) -> list[RoutableEngine]:
    producers = engines_producing(engines, result_kind)
    if not producers:
        raise NoEngineProducesKind(f"no catalogued engine produces `{result_kind}`")
    return producers


def _chosen(producers: list[RoutableEngine], engine: str, result_kind: str) -> RoutableEngine:
    chosen = next((candidate for candidate in producers if candidate.engine_slug == engine), None)
    if chosen is None:
        named = ", ".join(candidate.engine_slug for candidate in producers)
        raise InvalidArgument(f"engine `{engine}` does not produce `{result_kind}`; the engines that do: {named}")
    return chosen


def open_request(log: RoutingLog, request: str, intent_summary: str, participant_member_uuids: list[str], conversation: str) -> str:
    """Open a request, minted by the caller so its log can be opened first: its first event. Returns the request."""
    require_steward_session(log)
    require_request_uuid(request)
    if not participant_member_uuids:
        raise InvalidArgument("a request has at least one participant (--participant member_uuid)")
    fields = {
        "event_kind": REQUEST_OPENED,
        "request": request,
        "intent_summary": _text("--summary", intent_summary),
        "participant_member_uuids": [require_member_uuid("--participant", member) for member in participant_member_uuids],
        "conversation": _text("--conversation", conversation),
    }
    write_event(log, request, fields)
    return request


@dataclass(frozen=True, slots=True)
class Confirmation:
    """A member's confirmation of an ask's restatement, when one was given; routing never waits for it."""

    confirmed_by_member_uuid: str
    in_members_words: str


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    request: str
    ask: str | None  # None for a new ask, whose identifier is minted
    asked_in_members_words: str
    restated_intent: str
    result_kind: str
    engine: str | None  # None when no catalogued engine produces the kind
    reason: str
    confirmation: Confirmation | None
    second_classification: SecondClassification | None


@dataclass(frozen=True, slots=True)
class RecordedDecision:
    event_uuid: str
    ask: str
    engines_producing_kind: tuple[str, ...]


def _classified_ask(log: RoutingLog, decision: RoutingDecision) -> dict[str, Any]:
    """The fields every classification of an ask records, checked."""
    ask = decision.ask or log.mint()
    require_ask_identifier(ask)
    fields: dict[str, Any] = {
        "request": decision.request,
        "ask": ask,
        "asked_in_members_words": _text("--asked", decision.asked_in_members_words),
        "restated_intent": _text("--restated", decision.restated_intent),
        "classified_result_kind": _text("--result-kind", decision.result_kind),
        "reason": _text("--reason", decision.reason),
    }
    if decision.confirmation is not None:
        fields["confirmation"] = {
            "confirmed_by_member_uuid": require_member_uuid("--confirmed-by", decision.confirmation.confirmed_by_member_uuid),
            "in_members_words": _text("--confirmation", decision.confirmation.in_members_words),
        }
    if decision.second_classification is not None:
        fields["second_classification"] = {
            "result_kind": _text("--second-kind", decision.second_classification.result_kind),
            "classifier": _text("--second-classifier", decision.second_classification.classifier),
            "agrees": decision.second_classification.result_kind == decision.result_kind,
        }
    return fields


def record_routing(log: RoutingLog, engines: list[RoutableEngine], decision: RoutingDecision) -> RecordedDecision:
    """Record one routing decision for an ask. When no catalogued engine produces its kind, an `unproduced-kind` event is
    recorded instead, so these are counted by kind, and NoEngineProducesKind is raised so the ask goes to the member.
    Refused when the engine chosen does not produce the kind. A confirmation is recorded when the member gave one;
    routing never waits for it (`decision:2026-12-09-sharing-an-asks-restatement-is-an-option-that-never-holds-routing`)."""
    require_steward_session(log)
    require_opened_request(log, decision.request)
    classified = _classified_ask(log, decision)
    try:
        producers = _producers(engines, decision.result_kind)
    except NoEngineProducesKind as error:
        event_uuid = write_event(log, decision.request, {"event_kind": UNPRODUCED_KIND, **classified})
        raise NoEngineProducesKind(
            f"{error}: recorded as unproduced ({event_uuid}); bring the ask to the member (supply the result, change the ask, "
            "defer it, or bring an engine online)"
        ) from None
    if decision.engine is None:
        raise InvalidArgument(f"--engine names the engine chosen from those producing `{decision.result_kind}`")
    _chosen(producers, decision.engine, decision.result_kind)
    produced_by = [producer.engine_slug for producer in producers]
    fields = {"event_kind": ROUTING_DECISION, **classified, "engine": decision.engine, "engines_producing_kind": produced_by}
    return RecordedDecision(write_event(log, decision.request, fields), classified["ask"], tuple(produced_by))


@dataclass(frozen=True, slots=True)
class RoutingCorrection:
    request: str
    corrects_event_uuid: str  # the routing decision corrected
    result_kind: str
    engine: str
    reason: str
    corrected_by_member_uuid: str
    bound_crossed: str | None  # the slug of a bound of the engine first routed to, which the route crossed


def _bound_of(engines: list[RoutableEngine], engine: str, bound_slug: str) -> str:
    """The bound slug, when the catalogued engine states it; refused, naming the bounds it does state, otherwise."""
    found = require_catalogued(engines, engine)
    stated = [bound.bound_slug for bound in found.bounds]
    if bound_slug not in stated:
        raise InvalidArgument(f"`{engine}` states no bound `{bound_slug}` (its bounds: {', '.join(stated) or 'none'})")
    return bound_slug


def correct_routing(log: RoutingLog, engines: list[RoutableEngine], correction: RoutingCorrection) -> str:
    """Record a member's correction of a routing decision: the misroute record. Returns the correction's event UUID."""
    require_steward_session(log)
    events = require_opened_request(log, correction.request)
    decisions = (fields for fields in events if fields["event_kind"] == ROUTING_DECISION)
    corrected = next((fields for fields in decisions if fields["event_uuid"] == correction.corrects_event_uuid), None)
    if corrected is None:
        raise InvalidArgument(f"request {correction.request} has no routing decision {correction.corrects_event_uuid}")
    _chosen(_producers(engines, correction.result_kind), correction.engine, correction.result_kind)
    if (correction.result_kind, correction.engine) == (corrected["classified_result_kind"], corrected["engine"]):
        raise InvalidArgument("the correction routes the ask exactly as the decision did; nothing is corrected")
    fields = {
        "event_kind": ROUTING_CORRECTION,
        "request": correction.request,
        "ask": corrected["ask"],
        "corrects_event_uuid": correction.corrects_event_uuid,
        "was": {"result_kind": corrected["classified_result_kind"], "engine": corrected["engine"]},
        "corrected_to": {"result_kind": correction.result_kind, "engine": correction.engine},
        "reason": _text("--reason", correction.reason),
        "corrected_by_member_uuid": require_member_uuid("--corrected-by", correction.corrected_by_member_uuid),
    }
    if correction.bound_crossed is not None:
        fields["bound_crossed"] = _bound_of(engines, corrected["engine"], correction.bound_crossed)
    return write_event(log, correction.request, fields)
