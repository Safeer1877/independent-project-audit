# Reporting and checkable findings

Use one `REPORT.md`, one `findings.json` (schema in this directory), and optional evidence/checkpoint files. Keep reports outside the audited project unless the user explicitly approves an ignored location. Never export private code, secret values or personal data. The schema checks structure, not truth.

## REPORT.md

Start with scope, snapshot, audit mode, source-only/runtime status, one plain-language verdict, what is well built, what to fix first, and what was not checked. Explain what users can safely rely on today; avoid a single misleading score. Then include a compact system map and feature/workflow matrix (feature, criticality, source/runtime evidence, reliability, limitations), findings, claims ledger when requested or relevant, test/measurement results, operational cost and recovery where relevant, stage-specific readiness, and a prioritized roadmap including things to preserve. Report measured numbers with environment and workload; distinguish assumptions and estimates. Keep optional detail in evidence, not repeated prose.

## Evidence and findings

Use stable IDs. Each finding records kind, severity, evidence status, confidence, invariant, actual behavior/causal path, counterevidence/mitigation check, impact, references and verification/acceptance steps. Source proof includes snapshot, file, line range/symbol and relevant effective definitions. Runtime proof includes command, preconditions, expected and observed outcome, exit status and sanitized artifact path. Paths are relative to the target or output directory as explicitly identified. Link a probe when feasible; a file reference alone is not conclusive. Do not force runtime reproduction where unsafe; mark limits. Do not duplicate one root cause as several findings. Strengths and risks get the same scrutiny.

Worked example (fictional): F-01, high confirmed defect, runtime_verified, high confidence. An authorized user submits two refund requests for the same invoice and the total exceeds its amount. The invariant is owner-supplied; both requests and final ledger state were verified in disposable fixtures; a transaction/constraint search found no protection. Evidence: `evidence/refund-test.txt`, command and expected 10000 maximum vs observed 16000; acceptance test repeats the two requests and asserts total <= 10000. If only a missing local check was seen, label it hypothesis until the complete path is checked.

Claims ledger example: C-01, docs state "all retries are safe"; verdict partial, tested one operation only, evidence E-01 and untested network-loss cases. Claims never serve as implementation evidence.

## Coverage and scores

Record discovered units and critical workflows, source/runtime coverage separately, blocked tests and reasons. Use the six evidence statuses from the skill. A source-only score is not a runtime reliability score. Prefer bands: strong (substantial relevant proof), adequate (sound evidence with gaps), fragile (material weaknesses), unsuitable (demonstrated severe failures), unknown (insufficient evidence), N/A (irrelevant). If user requests numbers, predeclare categories and weights before judging; use 9–10 strong verified, 7–8 sound with gaps, 5–6 functional with important weaknesses/uncertainty, 3–4 significant fragility, 0–2 demonstrably absent/broken. Show denominator and excluded/unrated weight, never convert unknown to zero, and withhold definitive score for critical unknowns.

Use ready / conditional / not ready / insufficient evidence for relevant usage stages. Critical security, data-integrity, safety or recovery risks prevent unconditional production approval. Distinguish technical readiness from legal/compliance certification.

## Checkpoint

Write incrementally after each phase: run ID, snapshot and working-tree fingerprint, environment, mode/scope and budget, coverage IDs, evidence index, completed tasks, open hypotheses, outstanding tests, blockers and cleanup of audit-owned resources. Validate snapshot/environment on resume; invalidate affected evidence. A resumed review is not blind. In re-verify mode preserve previous IDs and report fixed / persists / regression / unverified with new evidence; don't assume unchanged files imply unchanged behavior.
