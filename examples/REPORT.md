# Example audit (fictional, not a measured result)

**Decision:** Not ready to handle real payments. A confirmed refund-integrity defect in this example can overpay a customer. The example does not claim actual tests were run.

**Fix first:** enforce the cumulative refund invariant atomically. **Preserve:** centralized validation. **Unknown:** concurrent requests, recovery and provider delivery were not verified.

Mode: quick; source-only illustration. Snapshot: fictional. Claim: "refunds never exceed invoice amount" — refuted by the illustrative causal path. F-01: high severity, source_verified (illustrative). See `findings.json` for the structured format. An actual report must link to a real file and line range or executed probe; this example uses fictional references. Do not treat this document as benchmark evidence.
