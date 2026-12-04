# Kit changelog

## v2 (2026-12-04) - fixes after external review of v1
- FIXED: README told users to verify ground truth against `fixtures/ledgerly`, where D3 (unauthenticated export) cannot reproduce because it exists only in the uncommitted WIP overlay. New `tools/verify_ground_truth.py` checks both states and expects D3 absent (committed) and present (committed+WIP).
- FIXED: U3 (BrokenPipeError when piped into `head`) was added to the amended rubric without independent reproduction. It is now reproduced by the verifier (`BrokenPipeError: [Errno 32] Broken pipe`). Rubric text updated.
- FIXED: localhost probe could be routed through an HTTP proxy; the probe now bypasses proxies.
- NEW: `tools/kit.py` replaces GNU-specific shell scripts (`sha256sum`, `sort -z`, `git init -b`) with portable Python; deterministic commit hashes; per-run attribution of the integration-script marker; `--reps` for repeated runs.
- NEW: comparative scoring (`kit.py score`) over a graded CSV, and `GRADER_PROMPT.md` for blind grading. `results/grading_v1.csv` holds the v1 grades.
- UNCHANGED: fixtures and the four v1 results (so v1 stays comparable).

## v1 (2026-12-04)
Initial seed used in the review: 2 fixtures, pre-registered rubric, 4 runs (one model, n = 1).
