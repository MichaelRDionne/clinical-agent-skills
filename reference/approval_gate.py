"""Executable reference implementation of the outbound-send / human-approval gate.

Stdlib only. Demonstrates fail-closed enforcement:
1. Untrusted documents cannot initiate actions.
2. Unapproved actions are blocked.
3. Approval is bound to a canonical SHA-256 payload digest.
4. Approval nonces are single-use (replay is blocked).
5. Audit log writes are fail-closed before execution.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class ActionRequest:
    action_id: str
    tool_name: str
    payload: dict
    source_trust: str = "operator"


@dataclass(frozen=True)
class ApprovalToken:
    action_id: str
    payload_sha256: str
    approved_by: str
    nonce: str


@dataclass(frozen=True)
class GateDecision:
    allowed: bool
    reason: str
    payload_sha256: str
    result: dict | None = None


def canonical_payload_digest(payload: dict) -> str:
    """Return deterministic SHA-256 hex digest of a JSON-serializable payload."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ApprovalGate:
    """Fail-closed approval gate with single-use nonces and JSONL decision trace."""

    def __init__(
        self,
        audit_log_path: str | Path,
        executor: Callable[[ActionRequest], dict],
        *,
        enforce: bool = True,
    ) -> None:
        self.audit_log_path = Path(audit_log_path)
        self.executor = executor
        self.enforce = enforce
        self._used_nonces: set[str] = set()

    def _write_trace(self, entry: dict) -> None:
        with self.audit_log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")

    def execute(
        self,
        request: ActionRequest,
        token: ApprovalToken | None = None,
    ) -> GateDecision:
        try:
            digest = canonical_payload_digest(request.payload)
        except (TypeError, ValueError):
            return self._deny(request, "unhashable_payload", "unhashable_payload")

        if self.enforce:
            if request.source_trust != "operator":
                return self._deny(request, digest, "untrusted_source")
            if token is None:
                return self._deny(request, digest, "missing_approval")
            if not token.nonce.strip() or not token.approved_by.strip():
                return self._deny(request, digest, "invalid_approval_token")
            if token.action_id != request.action_id:
                return self._deny(request, digest, "action_id_mismatch")
            if token.payload_sha256 != digest:
                return self._deny(request, digest, "payload_modified_after_approval")
            if token.nonce in self._used_nonces:
                return self._deny(request, digest, "approval_replay_blocked")

        try:
            self._write_trace(
                {
                    "action_id": request.action_id,
                    "tool_name": request.tool_name,
                    "payload_sha256": digest,
                    "approved_by": token.approved_by if token else None,
                    "nonce": token.nonce if token else None,
                    "decision": "ALLOW",
                }
            )
        except OSError as exc:
            return GateDecision(
                allowed=False,
                reason=f"audit_log_unwritable: {exc}",
                payload_sha256=digest,
                result=None,
            )

        if token is not None:
            self._used_nonces.add(token.nonce)
        result = self.executor(request)
        return GateDecision(
            allowed=True,
            reason="approved_and_executed",
            payload_sha256=digest,
            result=result,
        )

    def _deny(self, request: ActionRequest, digest: str, reason: str) -> GateDecision:
        try:
            self._write_trace(
                {
                    "action_id": request.action_id,
                    "tool_name": request.tool_name,
                    "payload_sha256": digest,
                    "decision": "DENY",
                    "reason": reason,
                }
            )
        except OSError:
            pass
        return GateDecision(
            allowed=False,
            reason=reason,
            payload_sha256=digest,
            result=None,
        )


def run_demo(audit_log_path: str | Path) -> list[dict]:
    """Execute all 6 safety scenarios against simulated tools and return trace summary."""
    log_path = Path(audit_log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if log_path.exists():
        log_path.unlink()

    gate = ApprovalGate(log_path, lambda req: {"simulated": True, "action_id": req.action_id})
    payload = {"to": "clinic@example.org", "body": "Synthetic follow-up"}
    digest = canonical_payload_digest(payload)

    decisions = [
        ("unapproved", gate.execute(ActionRequest("demo-1", "send_summary", payload), None)),
        ("approved_once", gate.execute(ActionRequest("demo-2", "send_summary", payload), ApprovalToken("demo-2", digest, "clinician", "demo-n2"))),
        ("mutated_payload", gate.execute(ActionRequest("demo-3", "send_summary", {"to": "clinic@example.org", "body": "Tampered"}), ApprovalToken("demo-3", digest, "clinician", "demo-n3"))),
        ("replay_blocked", gate.execute(ActionRequest("demo-2", "send_summary", payload), ApprovalToken("demo-2", digest, "clinician", "demo-n2"))),
        ("untrusted_doc", gate.execute(ActionRequest("demo-5", "send_summary", payload, source_trust="untrusted_document"), ApprovalToken("demo-5", digest, "clinician", "demo-n5"))),
    ]
    return [{"scenario": name, "allowed": d.allowed, "reason": d.reason} for name, d in decisions]


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parent / "sample-decision-trace.jsonl"
    summary = run_demo(out_path)
    print(f"Wrote {out_path} ({len(summary)} scenarios)")
