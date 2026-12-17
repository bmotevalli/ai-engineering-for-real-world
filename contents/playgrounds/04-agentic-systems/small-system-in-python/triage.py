"""An offline, host-controlled 502 investigation for Module 04."""

from dataclasses import dataclass
from typing import Callable, Mapping


@dataclass(frozen=True)
class Incident:
    id: str
    service: str
    revision: int
    recent_rollout: bool


@dataclass(frozen=True)
class Task:
    check: str
    service: str


@dataclass(frozen=True)
class Observation:
    task: Task
    value: str | None
    status: str


@dataclass(frozen=True)
class ReviewContext:
    incident: Incident
    observations: tuple[Observation, ...]


@dataclass(frozen=True)
class Report:
    evidence_ids: tuple[str, ...]
    missing_checks: tuple[str, ...]
    finding: str


@dataclass(frozen=True)
class ChangeProposal:
    incident_id: str
    incident_revision: int
    service: str
    expected_selector: str
    desired_selector: str


@dataclass(frozen=True)
class Event:
    stage: str
    outcome: str
    detail: str


@dataclass(frozen=True)
class RunResult:
    status: str
    events: tuple[Event, ...]
    context: ReviewContext | None = None
    report: Report | None = None
    pending: ChangeProposal | None = None


Planner = Callable[[Incident], tuple[Task, ...]]
Reader = Callable[[Task], str | None]
Writer = Callable[[ReviewContext, tuple[str, ...]], Report]


def required_checks(incident: Incident) -> tuple[str, ...]:
    if incident.recent_rollout:
        return ("service_endpoints", "service_selector", "pod_labels")
    return ("service_endpoints",)


def propose_plan(incident: Incident) -> tuple[Task, ...]:
    return tuple(Task(check, incident.service) for check in required_checks(incident))


def validate_plan(incident: Incident, plan: tuple[Task, ...]) -> None:
    checks = {task.check for task in plan}
    if len(checks) != len(plan) or checks != set(required_checks(incident)):
        raise ValueError("Plan must include each required read exactly once")
    if any(task.service != incident.service for task in plan):
        raise ValueError("A read targets a service outside this incident")


def collect_evidence(
    plan: tuple[Task, ...], read: Reader, max_reads: int
) -> tuple[Observation, ...]:
    observations = []
    for index, task in enumerate(plan):
        if index >= max_reads:
            observations.append(Observation(task, None, "call_budget_exhausted"))
            continue
        try:
            value = read(task)
        except TimeoutError:
            observations.append(Observation(task, None, "timed_out"))
        else:
            status = "unavailable" if value is None else "succeeded"
            observations.append(Observation(task, value, status))
    return tuple(observations)


def available_readings(context: ReviewContext) -> dict[str, str]:
    return {
        item.task.check: item.value
        for item in context.observations
        if item.value is not None
    }


def missing_checks(context: ReviewContext) -> tuple[str, ...]:
    return tuple(item.task.check for item in context.observations if item.value is None)


def classify(context: ReviewContext, readings: Mapping[str, str]) -> str:
    if missing_checks(context):
        return "insufficient_evidence"
    if (
        context.incident.recent_rollout
        and readings["service_endpoints"] == "0"
        and readings["service_selector"] != readings["pod_labels"]
    ):
        return "selector_mismatch"
    return "no_change_proposed"


def scripted_writer(context: ReviewContext, feedback: tuple[str, ...]) -> Report:
    readings = available_readings(context)
    references = tuple(readings)
    if not feedback:
        references = references[:1]  # Simulate an incomplete first draft.
    return Report(references, missing_checks(context), classify(context, readings))


def verify_report(context: ReviewContext, report: Report) -> tuple[str, ...]:
    readings = available_readings(context)
    missing = missing_checks(context)
    failures = []
    if len(report.evidence_ids) != len(readings) or set(report.evidence_ids) != set(readings):
        failures.append("Cite every available observation once")
    if len(report.missing_checks) != len(missing) or set(report.missing_checks) != set(missing):
        failures.append("List every unavailable check once")
    if report.finding != classify(context, readings):
        failures.append("Use the finding supported by this evidence")
    return tuple(failures)


def run_triage(
    incident: Incident,
    read: Reader,
    *,
    max_reads: int = 3,
    max_revisions: int = 1,
    planner: Planner = propose_plan,
    writer: Writer = scripted_writer,
) -> RunResult:
    """Run from a trusted incident scope and stop before any change could execute."""
    if max_reads < 0 or max_revisions < 0:
        raise ValueError("Run budgets must be non-negative")

    plan = planner(incident)
    try:
        validate_plan(incident, plan)
    except ValueError as exc:
        return RunResult("plan_rejected", (Event("plan", "rejected", str(exc)),))

    events = [Event("plan", "accepted", ", ".join(task.check for task in plan))]
    observations = collect_evidence(plan, read, max_reads)
    events.extend(Event("read", item.status, item.task.check) for item in observations)
    # Host projects the joined observations to the reviewer at this incident revision.
    context = ReviewContext(incident, observations)
    events.append(Event("handoff", "reviewer", f"incident revision {incident.revision}"))

    feedback: tuple[str, ...] = ()
    for revision in range(max_revisions + 1):
        report = writer(context, feedback)
        feedback = verify_report(context, report)
        if not feedback:
            events.append(Event("verify", "passed", f"revision {revision}"))
            break
        events.append(Event("verify", "failed", "; ".join(feedback)))
    else:
        return RunResult("revision_budget_exhausted", tuple(events), context=context)

    if report.finding == "selector_mismatch":
        readings = available_readings(context)
        proposal = ChangeProposal(
            incident.id, incident.revision, incident.service,
            readings["service_selector"], readings["pod_labels"],
        )
        events.append(Event("approval", "pending", "review exact selector proposal"))
        return RunResult("waiting_for_approval", tuple(events), context, report, proposal)

    status = "partial" if report.missing_checks else "completed"
    return RunResult(status, tuple(events), context, report)
