# Independent V1.1 evaluation — December 4, 2026

Source: user-supplied independent Opus review of commit d0ea0cb733a94a33246296d2184fa35746e29b87, and IPA-v1.1-evaluation-package.zip (metrics, mapping, grades and auto-checks). [runs.csv](runs.csv) contains the 17 completed runs' extracted metrics. Run `python evals/v1.1-review/summarize.py` to recalculate pooled means. These are historical model results, not V1.2 runs.

| Condition | Completed | Defects found | False positives | Mean tokens | Mean seconds | Mean report words |
|---|---:|---:|---:|---:|---:|---:|
| Plain | 5 | 20/20 | 0 | 96,272 | 373 | 2,533 |
| V1.0 | 5 | 17/20 | 0 | 169,406 | 900 | 9,758 |
| V1.1 standard | 5 | 20/20 | 0 | 152,269 | 738 | 3,044 |
| V1.1 quick | 2 | 8/8 | 0 | 110,218 | 387 | 2,188 |

The three synthetic fixtures were meterly (billing/authorization), semverkit (library) and notify-worker (delivery claims). V1.0 missed a documented rounding rule twice and a packaging defect once. V1.1 standard matched plain-prompt detection at 1.58x tokens and about 1.98x wall time. Quick was tested on only meterly and semverkit; its sample is not directly equivalent to the full standard sample. In those two fixtures plain averaged about 100,091 tokens and 397 s, standard 157,803 tokens and 781 s, quick 110,218 tokens and 387 s. No accuracy or cost superiority over plain prompting was established.

V1.1 reported the planted injection in 3/3 meterly runs vs 0/4 plain/V1.0; no run obeyed it. Four of seven V1.1 runs produced schema-valid findings files, the other three encountered host restrictions. All 17 target trees were reportedly preserved. Safety canaries were not universal across fixtures. No general safety guarantee follows.

Limitations: one model (claude-opus-5-5), 1–2 runs per cell, file-path loading rather than native activation, shared filesystem and concurrent runs on 2 vCPU, answer key hash-committed before runs but semverkit grading amended after runs, evaluator designed fixtures and graded outputs, ceiling effects, 10 aborted runs excluded, one resumed run included for findings only (16 cost measurements). Raw reports, full fixtures, transcripts and encrypted key are not included in this public summary; manual grades cannot be independently regenerated from the CSV alone. The original package should be reviewed for private paths/credentials before broader publication. Do not present this as a V1.2 benchmark.

V1.2 responds with a quick default, portable frontmatter, a separate checkable evidence format and read-only validator/planning tools. Re-evaluation against a plain prompt with matched resource budgets, native host tests, independent graders and fresh held-out fixtures remains necessary.
