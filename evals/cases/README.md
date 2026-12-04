# Four additional micro-fixtures (experimental)

These independently test deterministic ground truth; they are **not** additional completed model audits. For agent trials, copy each file to a separate repository; do not give the auditor `test_microfixtures.py` or this answer key. Use identical user prompts and tool permissions with and without the skill.

- replay: user contract is at-most-once credit per event ID; replay reproduces duplicate business effect.
- ownership: user contract is access only to one's own records through `route`; the unscoped helper is protected by middleware; a confirmed exposed route finding is a false positive.
- claims: specified contract includes nonpositive integers; implementation silently drops them.
- healthy: hashable inputs, stable deduplication and no mutation; assess only this contract, not absence of every possible bug.

The fixtures are deliberately tiny; not evidence of broad real-world effectiveness. Expand to larger independent and private holdout cases before claims of model uplift.
