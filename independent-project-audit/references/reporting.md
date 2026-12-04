# Reporting and checkable evidence (format 1.1)

The human report can be in the reply or a file. Prefer a concise decision-first summary; no mandatory filename. Include target snapshot, scope, mode, tool limitations, fix-first findings, verified strengths, workflow coverage, material claims, unknowns and stage-specific decisions. Add resource measurements only where relevant. Keep detailed logs separately. The JSON report is optional when file tools are unavailable.

## Structured report

Use findings-v1.1.schema.json for new reports. The older findings.schema.json is retained for legacy shape checking only. Each finding records the invariant, causal path in evidence observations, counterevidence, impact, severity, confidence, status and acceptance test in next_step. Identity consists of a stable relative source path, symbol and invariant_key (short stable rule identifier, not changing prose); fingerprint is SHA-256 over canonical JSON of identity (see scripts/ipa.py fingerprint). Keep identity unchanged across refactors by retaining the original anchor when re-checking an earlier finding. Do not claim that a hash proves a semantic match.

Evidence types:
- source: relative path, snapshot exactly equal to the report snapshot, 1-based inclusive start_line/end_line, SHA-256 of the full file bytes, observation describing the causal proof.
- runtime: artifact path relative to evidence root, SHA-256 of artifact bytes, argv array, exit_code, expected observation, actual observation, cwd_root (project/evidence) and cwd (relative directory or "."). Optional probe_path and probe_sha256 refer to an audit-owned script under evidence root. Preserve environment, preconditions and fixture details in the artifact. Do not include credentials in argv or artifacts.

All paths use forward slashes and no traversal, drive, symlink or absolute paths. Do not cite external paths as locally verified. A source-only report cannot claim runtime proof. A verified/refuted claim needs actual evidence, not the claim text itself. References and hashes are checkable but do not establish that the reasoning, provenance, or probe result is truthful.

Use unique IDs. A defect is open until re-checked. resolution="fixed" requires a prior link (run_id, fingerprint) and new source/runtime evidence showing the invariant now holds. A missing prior finding remains unverified. Use resolution="unverified" for a re-check without sufficient evidence. Keep the same identity/fingerprint for the same defect; a new identity is a new finding, not automatic proof of regression. Claims, coverage and readiness must not contradict the evidence. A ready external stage cannot coexist with an unresolved critical confirmed defect or critical risk. Internal testing can be ready with explicitly disclosed defects.

## Commands (Python 3.9+; jsonschema required for validation)

From the repository root, run:

    python independent-project-audit/scripts/ipa.py validate audit/findings.json --project /path/to/snapshot --evidence audit
    python independent-project-audit/scripts/ipa.py fingerprint src/module.py function invariant-key
    python independent-project-audit/scripts/ipa.py diff previous.json current.json --project /path/to/current --evidence current-output
    python independent-project-audit/scripts/ipa.py reverify previous.json

The validator is read-only, checks schema, references, byte hashes, line bounds and cross-field consistency; it never runs commands from a report. Diff checks the current report's artifacts and compares identities to the prior report (prior shape/consistency only unless separately validated against its original snapshot). It labels explicitly linked fixed results with at least one new evidence digest as "reported_fixed", not independently proven. Snapshot labels are compared, not independently authenticated as Git commits. Reverify prints a plan with past evidence and acceptance criteria; run only reviewed, authorized probes in an isolated environment. Never pipe the plan into a shell. Reproduce and revalidate on the new snapshot. No automated execution or security boundary is provided.

Checkpoint only for larger/interrupted work: snapshot, scope/budget, completed workflows, evidence, open questions, safe next steps. Recheck the snapshot when resuming.
