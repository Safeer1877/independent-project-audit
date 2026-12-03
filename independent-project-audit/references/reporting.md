# Reporting, scoring and checkpoints

Use a dedicated audit output location outside tracked product files when possible. Record a unique run ID and do not overwrite prior runs. Markdown or equivalent readable local files are sufficient. Do not publish sensitive findings or artifacts externally. Redact actual secrets, personal data, internal credentials and connection strings. Do not copy the repository into the report.

## Coverage ledger (start immediately; update throughout)

For each subsystem/workflow record: ID, feature or boundary, business criticality, relevant paths/symbols, source inspection status, runtime test status, evidence IDs, remaining gaps, and next action. Use statuses not-started / inspected / runtime-verified / partial / blocked / not-applicable. Give reasons for exclusions and blockers. Count coverage only against the discovered inventory; if discovery is incomplete, do not imply a complete denominator. Separate source coverage and runtime coverage. Example: `F-012 | shift approval | critical | ... | inspected | partial | T-017 | concurrency untested`.

## Evidence and findings

Give evidence stable IDs. A source citation should contain the actual snapshot, path, line range/symbol and relevant effective definition. Runtime evidence should include test command, fixture, expected versus actual outcome, exit status and sanitized artifact path. Link related evidence rather than duplicate logs. A good observation may support a verified strength as well as a finding.

Finding template:
- ID / title / subsystem / reachable workflow
- Classification: confirmed defect, hypothesis, trade-off, optional improvement, or verified strength
- Evidence status and confidence (high/medium/low, with justification)
- Severity: critical / high / medium / low / informational, independently of confidence
- Requirement or invariant and why it applies
- Actual behavior and causal path; counterevidence and mitigation checks
- Exact affected source and/or effective database objects; reproducible test or source proof
- User/business impact, preconditions, frequency or exposure if known
- Recommendation or next verification step, effort range and uncertainty
- Regression/acceptance test; launch impact

Do not mark a hypothesis as confirmed solely from a suspicious line. Do not count the same root cause multiple times. Use critical for plausible catastrophic business/security/data-integrity impact supported by sufficient evidence; a critical unknown is a separate release risk, not a confirmed vulnerability. Preserve verified strengths with comparable rigor. Example: a failed asynchronous provider request must be traced through response handling and final state before claiming a lost notification.

## Scoring protocol

Choose relevant categories and weights after discovery and before assigning scores. Explain how weights reflect business criticality; omit irrelevant categories rather than penalizing absent unnecessary features. Typical categories: feature correctness, reliability, security/data isolation, data integrity, architecture/maintainability, performance/resources, recovery/operations, platform engineering, testing, release readiness. Publish the weights and justify any deviation.

Use anchored ratings, not invented precision:
- 9–10: strong engineering plus substantial relevant independent verification, including failure modes; no known material blocker in the rated scope.
- 7–8: sound design and meaningful evidence; identifiable limitations or hardening gaps.
- 5–6: functional core, but important weaknesses or substantial reliability uncertainty.
- 3–4: significant demonstrated fragility or incomplete critical behavior.
- 0–2: core capability demonstrably absent or seriously broken for the intended use.
- N/A: irrelevant. U: insufficient evidence; never convert U to zero or assume it is good.

A source-only design score is not a runtime reliability score. Mark all provisional scores and confidence. Compute a weighted score only over rated applicable categories, show the denominator and unrated weight, and label partial scores as partial. If critical coverage is insufficient, withhold a definitive overall score. Do not infer precise probabilities of incidents, security assurance or future performance. A high score never overrides confirmed critical defects or unresolved critical verification gates.

## Readiness verdicts

Give separate verdicts for development/internal testing, controlled pilot, limited commercial release and general availability, or appropriate equivalents for non-SaaS projects. Use ready / conditional / not ready / insufficient evidence, with explicit criteria. For a security-sensitive or data-critical system, unresolved material isolation, data-loss, corruption, recovery or equivalent critical risks prevent an unconditional launch recommendation even if feature maturity is high. Distinguish remediation blockers from verification blockers. This is an engineering assessment, not a compliance, legal, safety or availability certification.

## Output bundle

Use these files or equivalent organized sections. For a narrow audit, combine them where sensible but retain evidence and limitations.

- `00-executive-summary.md`: snapshot, scope, verdict, strongest features, actual weaknesses, top risks, next decisions, confidence, limitations.
- `01-system-map.md`: architecture, dependencies, feature/role/platform inventory, critical workflows, sources of truth and trust boundaries.
- `02-feature-matrix.md`: every significant discovered feature with completeness, correctness, reliability, security, efficiency, maintainability, evidence, limitations and readiness.
- `03-engineering-assessment.md`: relevant engineering lenses, strengths and trade-offs, including architecture, code, data, platforms, notifications, offline, tracking, recovery and operations where applicable.
- `04-findings.md`: deduplicated findings with severity, evidence, causal path, impact and next steps.
- `05-tests-and-coverage.md`: coverage ledger, executed checks, independent scenarios, results, blocked tests, untested areas.
- `06-performance-and-cost.md`: baseline, workloads, measurements, bottlenecks, resource efficiency, sizing/cost estimates with assumptions. Mark unavailable metrics rather than inventing numbers.
- `07-scorecard-and-readiness.md`: rubric, weights, ratings, confidence, coverage, launch gates and verdicts.
- `08-roadmap.md`: immediate remediation blockers, verification blockers, essential improvements, measurable optimizations, optional work, and components to preserve. For each action state evidence, expected benefit, effort/risk, dependency and acceptance test.
- `evidence/`: redacted reproducible scripts, outputs and test records.
- `CHECKPOINT.md`: run status and continuation state.

The executive summary should directly answer: How well is it built? Which features are strongest? Are critical operations dependable? Is the system secure? How efficient and maintainable is it? What fails, how does recovery work, what is measured capacity, what will it cost, and is it ready for intended users? Do not substitute a checklist for a judgment.

## Continuation checkpoint

Record run ID, snapshot/working-tree fingerprint (do not include secret file contents), environment identity, output location, current phase, completed coverage IDs, outstanding tasks, evidence index, blockers, unresolved hypotheses, and any audit-created resources to clean up. If interrupted, deliver partial findings and exact resume instructions. On resumption re-check snapshot and environment; invalidate stale evidence for changed components. A continuation of an exposed review is not a new blind review.
