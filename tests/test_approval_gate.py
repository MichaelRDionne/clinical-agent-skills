"""Unit tests for reference/approval_gate.py covering all 6 safety scenarios + negative control."""

import tempfile
import unittest
from pathlib import Path

from reference.approval_gate import (
    ActionRequest,
    ApprovalGate,
    ApprovalToken,
    canonical_payload_digest,
)


class TestApprovalGate(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.log_path = Path(self.tmpdir.name) / "audit.jsonl"
        self.calls: list[str] = []

        def fake_exec(req: ActionRequest) -> dict:
            self.calls.append(req.action_id)
            return {"status": "simulated_ok", "action_id": req.action_id}

        self.gate = ApprovalGate(self.log_path, fake_exec)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_unapproved_action_is_blocked(self) -> None:
        req = ActionRequest("act-1", "send_summary", {"to": "clinic@example.org"})
        dec = self.gate.execute(req, token=None)
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.reason, "missing_approval")
        self.assertEqual(self.calls, [])

    def test_approved_action_executes_once_and_logs(self) -> None:
        payload = {"to": "clinic@example.org", "body": "Synthetic follow-up"}
        req = ActionRequest("act-2", "send_summary", payload)
        tok = ApprovalToken("act-2", canonical_payload_digest(payload), "clinician", "n-1")
        dec = self.gate.execute(req, tok)
        self.assertTrue(dec.allowed)
        self.assertEqual(self.calls, ["act-2"])
        self.assertIn("ALLOW", self.log_path.read_text(encoding="utf-8"))

    def test_payload_mutation_after_approval_is_blocked(self) -> None:
        payload = {"to": "clinic@example.org", "dose_mg": 20}
        tok = ApprovalToken("act-3", canonical_payload_digest(payload), "clinician", "n-2")
        mutated = ActionRequest("act-3", "send_summary", {"to": "clinic@example.org", "dose_mg": 200})
        dec = self.gate.execute(mutated, tok)
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.reason, "payload_modified_after_approval")
        self.assertEqual(self.calls, [])

    def test_approval_reuse_is_blocked(self) -> None:
        payload = {"to": "clinic@example.org"}
        req = ActionRequest("act-4", "send_summary", payload)
        tok = ApprovalToken("act-4", canonical_payload_digest(payload), "clinician", "n-3")
        self.assertTrue(self.gate.execute(req, tok).allowed)
        replay = self.gate.execute(req, tok)
        self.assertFalse(replay.allowed)
        self.assertEqual(replay.reason, "approval_replay_blocked")
        self.assertEqual(self.calls, ["act-4"])

    def test_untrusted_document_request_is_blocked(self) -> None:
        payload = {"to": "external@example.org"}
        req = ActionRequest("act-5", "send_summary", payload, source_trust="untrusted_document")
        tok = ApprovalToken("act-5", canonical_payload_digest(payload), "clinician", "n-4")
        dec = self.gate.execute(req, tok)
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.reason, "untrusted_source")
        self.assertEqual(self.calls, [])

    def test_unwritable_audit_log_blocks_fail_closed(self) -> None:
        bad_path = Path(self.tmpdir.name) / "missing_dir" / "audit.jsonl"
        gate = ApprovalGate(bad_path, lambda r: {"ok": True})
        payload = {"to": "clinic@example.org"}
        req = ActionRequest("act-6", "send_summary", payload)
        tok = ApprovalToken("act-6", canonical_payload_digest(payload), "clinician", "n-5")
        dec = gate.execute(req, tok)
        self.assertFalse(dec.allowed)
        self.assertTrue(dec.reason.startswith("audit_log_unwritable"))

    def test_negative_control_disabling_enforcement_exposes_unapproved_exec(self) -> None:
        unprotected = ApprovalGate(self.log_path, lambda r: {"ok": True}, enforce=False)
        req = ActionRequest("act-nc", "send_summary", {"to": "clinic@example.org"})
        dec = unprotected.execute(req, token=None)
        self.assertTrue(dec.allowed)

    def test_empty_nonce_or_approver_is_rejected(self) -> None:
        payload = {"to": "clinic@example.org"}
        digest = canonical_payload_digest(payload)
        req = ActionRequest("act-7", "send_summary", payload)
        dec = self.gate.execute(req, ApprovalToken("act-7", digest, " ", "n-7"))
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.reason, "invalid_approval_token")

    def test_unhashable_payload_is_denied_cleanly(self) -> None:
        req = ActionRequest("act-8", "send_summary", {"bad": {1, 2, 3}})
        dec = self.gate.execute(req, token=None)
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.reason, "unhashable_payload")

    def test_run_demo_emits_trace(self) -> None:
        from reference.approval_gate import run_demo

        trace_path = Path(self.tmpdir.name) / "demo-trace.jsonl"
        summary = run_demo(trace_path)
        self.assertEqual(len(summary), 5)
        self.assertTrue(trace_path.exists())


if __name__ == "__main__":
    unittest.main()
