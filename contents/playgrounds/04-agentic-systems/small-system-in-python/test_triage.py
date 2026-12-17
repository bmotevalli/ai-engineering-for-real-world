import unittest
from dataclasses import replace

from triage import ChangeProposal, Incident, Report, propose_plan, run_triage


class TriageTests(unittest.TestCase):
    incident = Incident("INC-502", "api", 7, recent_rollout=True)
    readings = {"service_endpoints": "0", "service_selector": "app=api-v1", "pod_labels": "app=api-v2"}

    def read(self, task):
        return self.readings[task.check]

    def test_rollout_mismatch_waits_with_exact_proposal_after_refinement(self):
        result = run_triage(self.incident, self.read)

        self.assertEqual(result.status, "waiting_for_approval")
        self.assertEqual(result.pending, ChangeProposal("INC-502", 7, "api", "app=api-v1", "app=api-v2"))
        self.assertEqual(
            [event.outcome for event in result.events if event.stage == "verify"],
            ["failed", "passed"],
        )

    def test_out_of_scope_plan_is_rejected_before_any_read(self):
        def invalid_plan(incident):
            endpoints, selector, pods = propose_plan(incident)
            return endpoints, selector, replace(pods, service="billing")

        def unexpected_read(task):
            self.fail(f"Dispatched a read before validating the plan: {task}")

        result = run_triage(self.incident, unexpected_read, planner=invalid_plan)
        self.assertEqual(result.status, "plan_rejected")
        self.assertIsNone(result.pending)

    def test_timeout_preserves_evidence_but_cannot_produce_proposal(self):
        def timeout(task):
            if task.check == "pod_labels":
                raise TimeoutError
            return self.read(task)

        result = run_triage(self.incident, timeout)

        self.assertEqual(result.status, "partial")
        self.assertEqual(result.report.evidence_ids, ("service_endpoints", "service_selector"))
        self.assertEqual(result.report.missing_checks, ("pod_labels",))
        self.assertEqual(result.context.observations[-1].status, "timed_out")
        self.assertIsNone(result.pending)

    def test_exhausted_budget_skips_remaining_reads(self):
        calls = []

        def record(task):
            calls.append(task.check)
            return self.read(task)

        result = run_triage(self.incident, record, max_reads=1)

        self.assertEqual(calls, ["service_endpoints"])
        self.assertEqual(result.report.missing_checks, ("service_selector", "pod_labels"))
        self.assertTrue(all(item.status == "call_budget_exhausted" for item in result.context.observations[1:]))
        self.assertIsNone(result.pending)

    def test_writer_cannot_force_change_through_verification(self):
        attempts = []

        def stubborn_writer(context, feedback):
            attempts.append(feedback)
            return Report(("service_endpoints",), (), "selector_mismatch")

        result = run_triage(self.incident, self.read, writer=stubborn_writer)

        self.assertEqual(len(attempts), 2)
        self.assertTrue(attempts[-1])
        self.assertEqual(result.status, "revision_budget_exhausted")
        self.assertIsNone(result.report)
        self.assertIsNone(result.pending)

    def test_endpoint_only_plan_completes_without_change(self):
        baseline = replace(self.incident, recent_rollout=False)
        result = run_triage(baseline, self.read)

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.report.evidence_ids, ("service_endpoints",))
        self.assertIsNone(result.pending)
