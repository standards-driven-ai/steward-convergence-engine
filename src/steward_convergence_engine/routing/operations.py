"""The steward's routing use-cases: open a request, record a routing decision, record a correction, and say how to
start the chosen engine's session. The steward session decides; these check the decision against the catalog and the
log, and record it (`guideline:routing` § The Routing Tool).
"""

import datetime
import shlex
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from convergence_engine_kernel.discovery.sources import is_remote
from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.identity import uuid_version

from steward_convergence_engine.messages.holders import require_identifier
from steward_convergence_engine.messages.steward_mail import StewardSession, engine_session_environment
from steward_convergence_engine.routing.catalog import RoutableEngine, engines_producing
from steward_convergence_engine.routing.request_log import (
    REQUEST_OPENED,
    ROUTING_CORRECTION,
    ROUTING_DECISION,
    add_event,
    read_events,
)

# The harness command an engine session is started with: interactive, in auto mode (`guideline:engine-sessions`).
HARNESS_COMMANDS = {"claude-code": ["claude", "--permission-mode", "auto"], "opencode": ["opencode"]}


class NoEngineProducesKind(InvalidArgument):
    """No catalogued engine produces the result kind: the ask is brought to the member, not routed."""


@dataclass(frozen=True, slots=True)
class RoutingLog:
    log_root: Path  # the request log in the group workspace
    session_id: str  # the steward session writing
    now: Callable[[], datetime.datetime]
    mint: Callable[[], str]  # a time-ordered UUID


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


def _member(name: str, value: str) -> str:
    if uuid_version(value) is None:
        raise InvalidArgument(f"{name} `{value}` is not a member_uuid")
    return value


def _require_session(log: RoutingLog) -> None:
    if not log.session_id.strip():
        raise InvalidArgument("--session-id names the steward session writing the event")


def _require_opened(log: RoutingLog, request: str) -> list[dict[str, Any]]:
    events = [event.fields for event in read_events(log.log_root, request)]
    if not any(fields["event_kind"] == REQUEST_OPENED for fields in events):
        raise InvalidArgument(f"request {request} was never opened in this request log; open it first")
    return events


def _producers(engines: list[RoutableEngine], result_kind: str) -> list[RoutableEngine]:
    producers = engines_producing(engines, result_kind)
    if not producers:
        raise NoEngineProducesKind(
            f"no catalogued engine produces `{result_kind}`: bring the ask to the member (supply the result, change the ask, "
            "defer it, or bring an engine online)"
        )
    return producers


def _chosen(producers: list[RoutableEngine], engine: str, result_kind: str) -> RoutableEngine:
    chosen = next((candidate for candidate in producers if candidate.engine_slug == engine), None)
    if chosen is None:
        named = ", ".join(candidate.engine_slug for candidate in producers)
        raise InvalidArgument(f"engine `{engine}` does not produce `{result_kind}`; the engines that do: {named}")
    return chosen


def open_request(log: RoutingLog, intent_summary: str, participant_member_uuids: list[str], conversation: str) -> str:
    """Open a request: its first event. Returns the request's identifier."""
    _require_session(log)
    if not participant_member_uuids:
        raise InvalidArgument("a request has at least one participant (--participant member_uuid)")
    request = log.mint()
    add_event(
        log.log_root,
        request,
        {
            "event_uuid": log.mint(),
            "event_kind": REQUEST_OPENED,
            "request": request,
            "intent_summary": _text("--summary", intent_summary),
            "participant_member_uuids": [_member("--participant", member) for member in participant_member_uuids],
            "conversation": _text("--conversation", conversation),
            "session_id": log.session_id,
            "occurred_at": _utc(log.now()),
        },
    )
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
    engine: str
    reason: str
    confirmation: Confirmation | None
    second_classification: SecondClassification | None


@dataclass(frozen=True, slots=True)
class RecordedDecision:
    event_uuid: str
    ask: str
    engines_producing_kind: tuple[str, ...]


def record_routing(log: RoutingLog, engines: list[RoutableEngine], decision: RoutingDecision) -> RecordedDecision:
    """Record one routing decision for an ask. Refused when no engine produces the kind or the engine chosen does not. A
    confirmation is recorded when the member gave one; routing never waits for it
    (`decision:2026-12-09-sharing-an-asks-restatement-is-an-option-that-never-holds-routing`)."""
    _require_session(log)
    _require_opened(log, decision.request)
    producers = _producers(engines, decision.result_kind)
    _chosen(producers, decision.engine, decision.result_kind)
    ask = decision.ask or log.mint()
    require_identifier("ask", ask)
    fields: dict[str, Any] = {
        "event_uuid": log.mint(),
        "event_kind": ROUTING_DECISION,
        "request": decision.request,
        "ask": ask,
        "asked_in_members_words": _text("--asked", decision.asked_in_members_words),
        "restated_intent": _text("--restated", decision.restated_intent),
        "classified_result_kind": decision.result_kind,
        "engine": decision.engine,
        "engines_producing_kind": [producer.engine_slug for producer in producers],
        "reason": _text("--reason", decision.reason),
    }
    if decision.confirmation is not None:
        fields["confirmation"] = {
            "confirmed_by_member_uuid": _member("--confirmed-by", decision.confirmation.confirmed_by_member_uuid),
            "in_members_words": _text("--confirmation", decision.confirmation.in_members_words),
        }
    if decision.second_classification is not None:
        fields["second_classification"] = {
            "result_kind": _text("--second-kind", decision.second_classification.result_kind),
            "classifier": _text("--second-classifier", decision.second_classification.classifier),
            "agrees": decision.second_classification.result_kind == decision.result_kind,
        }
    fields |= {"session_id": log.session_id, "occurred_at": _utc(log.now())}
    add_event(log.log_root, decision.request, fields)
    return RecordedDecision(fields["event_uuid"], ask, tuple(fields["engines_producing_kind"]))


@dataclass(frozen=True, slots=True)
class RoutingCorrection:
    request: str
    corrects_event_uuid: str  # the routing decision corrected
    result_kind: str
    engine: str
    reason: str
    corrected_by_member_uuid: str


def correct_routing(log: RoutingLog, engines: list[RoutableEngine], correction: RoutingCorrection) -> str:
    """Record a member's correction of a routing decision: the misroute record. Returns the correction's event UUID."""
    _require_session(log)
    events = _require_opened(log, correction.request)
    corrected = next(
        (
            fields
            for fields in events
            if fields["event_kind"] == ROUTING_DECISION and fields["event_uuid"] == correction.corrects_event_uuid
        ),
        None,
    )
    if corrected is None:
        raise InvalidArgument(f"request {correction.request} has no routing decision {correction.corrects_event_uuid}")
    _chosen(_producers(engines, correction.result_kind), correction.engine, correction.result_kind)
    if (correction.result_kind, correction.engine) == (corrected["classified_result_kind"], corrected["engine"]):
        raise InvalidArgument("the correction routes the ask exactly as the decision did; nothing is corrected")
    event_uuid = log.mint()
    add_event(
        log.log_root,
        correction.request,
        {
            "event_uuid": event_uuid,
            "event_kind": ROUTING_CORRECTION,
            "request": correction.request,
            "ask": corrected["ask"],
            "corrects_event_uuid": correction.corrects_event_uuid,
            "was": {"result_kind": corrected["classified_result_kind"], "engine": corrected["engine"]},
            "corrected_to": {"result_kind": correction.result_kind, "engine": correction.engine},
            "reason": _text("--reason", correction.reason),
            "corrected_by_member_uuid": _member("--corrected-by", correction.corrected_by_member_uuid),
            "session_id": log.session_id,
            "occurred_at": _utc(log.now()),
        },
    )
    return event_uuid


def start_hint(log: RoutingLog, engines: list[RoutableEngine], request: str, engine: str, harness: str) -> str:
    """The command that starts the engine's session for the request in a session host the person can attach to, with the
    environment that lets the engine find the request's message queue."""
    found = next((candidate for candidate in engines if candidate.engine_slug == engine), None)
    if found is None:
        raise InvalidArgument(f"engine `{engine}` is not in this machine's engine catalog")
    if is_remote(found.repository):
        raise InvalidArgument(
            f"engine `{engine}` is catalogued from {found.repository}, not a local checkout; clone it and read-engine the clone"
        )
    if harness not in HARNESS_COMMANDS:
        raise InvalidArgument(f"harness `{harness}` is not one of {', '.join(sorted(HARNESS_COMMANDS))}")
    environment = engine_session_environment(StewardSession(log.log_root, request, log.session_id, log.now, log.mint))
    assignments = [f"{name}={value}" for name, value in environment.items()]
    session_name = f"{engine}-{request[-12:]}"
    command = ["tmux", "new-session", "-d", "-s", session_name, "-c", found.repository, "env", *assignments, *HARNESS_COMMANDS[harness]]
    return f"{shlex.join(command)}\ntmux attach -t {shlex.quote(session_name)}"
