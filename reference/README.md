# Executable Approval Gate Reference

Stdlib-only reference implementation of `outbound-send-gate` and `clinical-change-control`.

## Enforced Invariants
1. **Untrusted-source block:** Requests with `source_trust != "operator"` are denied.
2. **Explicit approval:** Unapproved requests are denied.
3. **Payload binding:** Approval tokens bind to a canonical SHA-256 digest of the payload; post-approval mutation is denied.
4. **Single-use nonces:** Reusing an approval token is denied.
5. **Fail-closed audit log:** If the JSONL decision trace cannot be written, execution is denied.

## Run
```bash
python3 reference/approval_gate.py
python3 -m unittest discover -s tests -v
```

Sample output trace: [`sample-decision-trace.jsonl`](sample-decision-trace.jsonl).
