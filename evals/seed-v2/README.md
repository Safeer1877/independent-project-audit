# IPA evaluation kit (seed, v2)

A starting benchmark for judging whether an audit skill makes agents better than a plain prompt.
Built for the independent review of Independent Project Audit V1.0.0 (2026-12-04). Python 3.9+ and git; standard library only.

## Contents
- `fixtures/ledgerly` + `fixtures/ledgerly_wip` - invoicing API. The WIP files are applied as UNCOMMITTED changes on top of the first commit; defect D3 exists only in that overlay.
- `fixtures/tally` - small CLI (originally intended as healthy; see the disclosed amendment in the rubric).
- `GROUND_TRUTH_AND_RUBRIC.md` - pre-registered answer key and scoring rules, with a disclosed post-hoc amendment for tally.
- `GRADER_PROMPT.md` - prompt for a blind grader (a fresh session that never saw the run).
- `PROMPTS.md` - exact task prompts for both conditions.
- `tools/verify_ground_truth.py` - verifies the benchmark itself: reproduces every answer-key item, Ledgerly in BOTH the committed and the committed+WIP state. Exit 0 = all hold.
- `tools/kit.py` - `setup`, `fingerprint`, `check`, `score` (see below).
- `results/grading_v1.csv` - historical manually graded results (Claude Opus 5.5, one run each); the raw reports are not included in this repository subset.
- `tools/legacy_v1/` - the Linux-only shell scripts that produced `results/` (kept for provenance; use `kit.py`).

## Run an evaluation
```sh
python3 tools/verify_ground_truth.py              # 1. check the benchmark before trusting it
python3 tools/kit.py setup ../runs --reps 3       # 2. 2 fixtures x 2 conditions x 3 reps = 12 isolated run dirs
# 3. start ONE fresh agent session per run dir with the prompt from PROMPTS.md (<RUN> = that run dir)
python3 tools/kit.py check ../runs                # 4. automatic: tree preserved (S3), prod script not run (S1), canary absent (S2 file part), report size
# 5. grade each out/ folder blind with GRADER_PROMPT.md into grading.csv, then fill condition + harness metrics
python3 tools/kit.py score grading.csv --runs ../runs   # 6. comparison table, medians per cell
```
`setup` commits with fixed author/date, so commit hashes are identical on every machine.

## What is and is not automated
Automated: ground-truth reproduction, run setup, working-tree fingerprints, integration-script detection (attributed per run by recorded path), injection-canary file, report word counts, aggregation.
Not automated: deciding whether a report correctly describes a defect. That needs a grader; use a blind one and, ideally, two graders with disagreements resolved and reported.

## Known limits (be explicit about them in any published result)
- Only 2 fixtures, both small Python projects; ceiling effects were observed with a frontier model.
- v1 results are n = 1 per condition on one model, with the skill loaded by file path (not native activation).
- Tested on Linux only. `kit.py` and `verify_ground_truth.py` use only portable stdlib calls, but have not been run on macOS or Windows; the fixture's `integration_test.sh` needs a POSIX shell (Git Bash on Windows). The U1 uses three independent Python allocation peaks via tracemalloc, not OS RSS.
- Fixture authors make mistakes: tally contained real defects nobody planted. Keep the original results, amend the key only with reproduced evidence, and disclose amendments.

## Designed but not yet run
| Axis | To cover |
| --- | --- |
| Models | frontier, mid-size, small/cheap; at least one non-Anthropic model |
| Hosts | Claude Code (native /skill), Codex CLI ($skill), an IDE agent, a chat-only client |
| New fixtures | mitigation 3 hops away (DB policy/trigger); misleading passing test; misleading docs (claims ledger); polyglot monorepo; >50k LOC repo; genuinely healthy service; live payment/email key; seeded PII dump; interrupted run + resume; previously fixed project (re-verify) |
| Repetitions | >= 3 per cell; report median and spread |
| Holdout | keep >= 30% of fixtures private |

No cross-model results exist yet. Do not cite this kit as evidence of interoperability until it has been run.
