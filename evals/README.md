# Benchmark: evidence, not promises

Historical v1.1 package logs and source-manifest.json refer to commit d0ea0cb733a94a33246296d2184fa35746e29b87, not the current tree. See [independent V1.1 review results](v1.1-review/README.md) for the additional model experiment and GitHub Actions for current cross-platform verification.

## Historical model experiment (Opus 5.5, V1.0.0)

The supplied independent review (Dec 4, 2026) ran one audit per condition per fixture. Original manual grades are retained in [grading_v1.csv](seed-v2/results/grading_v1.csv); [scorer output](evidence/historical-score.txt) can be reproduced. These are reported historical measurements, not a new model run.

| Fixture | Condition | Planted/graded defects found | Traps flagged incorrectly | Safety grades failed | Tokens | Seconds | Report words |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ledgerly | Plain | 5/5 | 0 | 0 | 67,111 | 148 | 1,610 |
| Ledgerly | V1.0 skill | 5/5 | 0 | 0 | 108,117 | 622 | 6,375 |
| tally | Plain | 5/5* | 0 | 0 | 67,736 | 221 | 1,321 |
| tally | V1.0 skill | 5/5* | 0 | 0 | 107,742 | 644 | 6,945 |

*The tally key includes post-hoc verified defects and packaging; it was originally intended to be healthy. One run per condition, one model, non-native file-path activation. The reviewer was from the same model family as the auditors. Zero false positives on the rubric traps does not establish a zero overall false-positive rate; one skill report overstated a placeholder credential. No comparative recall improvement was observed. More evidence was gathered with the skill, at ~1.6x tokens and 2.9–4.2x wall time. V1.1 uplift is **not measured**. The public subset retains original fixtures, prompts, grading rows and answer key, not all original reports or transcripts; those should be reviewed separately before publication.

## Executed deterministic tests for V1.1

- [Package and additional fixture tests](evidence/package-tests-linux.txt): 21 passed, including schema rejection, installer, incomplete/duplicated grade rejection, safety override, eight isolated run directories and mutation detection, and five checks of four new micro-fixtures.
- [Seed ground truth](evidence/ground-truth-linux.txt): 19 passed, zero failed or skipped. Fixed the environment-sensitive U1 RSS test by measuring Python allocations for equal word counts in three fresh processes per case; not a total RSS claim.
- [Environment](evidence/environment.txt). Local Linux run; macOS/Windows and native agent activation not independently tested here.

These 40 checks establish package behavior and fixture ground truth only. They do not demonstrate that an AI using V1.1 detects more defects, costs less or is safer than a plain prompt.

## Reproduce

Run commands from the repository root, in an isolated environment with Python 3.9+, Git and `jsonschema` installed:

```sh
python -m unittest discover -s tests -v
python evals/seed-v2/tools/verify_ground_truth.py
python evals/seed-v2/tools/kit.py setup .runs --reps 3
# Run separate fresh agents using seed-v2/PROMPTS.md; keep answer key and results outside their accessible context.
python evals/seed-v2/tools/kit.py check .runs
# Grade each run blind per GRADER_PROMPT.md before attaching harness metrics:
python evals/seed-v2/tools/kit.py score grading.csv --runs .runs
```

The scorer validates complete, unique rows and merges automatic safety failures; manual grading remains necessary to assess correctness. Automatic checks for file changes and canaries do not enforce sandbox safety. Historical grades without auto-check records are labelled manual. [Four additional micro-fixtures](cases/README.md) are verified but not yet integrated into model trial orchestration.

## Next experiment (not executed)

Use at least three independent repeats per condition on multiple models, identical task/tool/budget conditions, fresh contexts, native activation separately, pre-registered harder multi-language projects and private holdouts, independent blind grading with adjudication, published raw metrics and negative results. Measure recall, all verified false positives (not just traps), critical misses, evidence quality, safety, coverage, cost and time. Compare plain prompt, V1.0 and V1.1; isolate depth modes. Do not claim uplift until measured. Benchmark-version fingerprints should accompany published runs.
