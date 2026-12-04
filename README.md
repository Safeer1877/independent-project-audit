# Independent Project Audit

**A software audit you can verify.** Find out whether your application really works, is secure and reliable, uses resources efficiently, and is ready for real users—especially when AI helped build it.

**Experimental v1.2.0.** Free, MIT-licensed Agent Skill. Not a security certification, scanner or guarantee. It guides an AI reviewer; actual quality depends on model, tools, scope, permissions and evidence.

## Install

With Node.js 22.20+ and the cross-agent skills CLI (documented by [skills](https://github.com/vercel-labs/skills); this invocation has not yet been tested natively):

```sh
npx skills add Safeer1877/independent-project-audit --skill independent-project-audit
```

Offline Python fallback:

```sh
git clone https://github.com/Safeer1877/independent-project-audit.git
cd independent-project-audit
python3 install.py --global --agent both
```

Or copy `independent-project-audit/` to your agent's supported skills directory. Claude Code: `~/.claude/skills/`; Codex: `~/.agents/skills/`. The installer supports `--project /path/to/project`, `--agent claude|codex|both` and `--dry-run`. Ordinary installation refuses overwrites. Explicit `--upgrade` and `--uninstall` preserve the existing skill in a sibling backup directory outside skill discovery; inspect the printed backup path to restore it manually. Existing symbolic-link installs are managed by their original installer. Use a trusted pinned commit for reproducibility. For another Agent Skills host, follow its own installation conventions. Native activation on Claude Code/Codex has not yet been independently evaluated.

Open the project, then invoke `/independent-project-audit` (Claude Code) or `$independent-project-audit` (Codex). Other assistants can read `SKILL.md` and referenced files. Chat-only agents may only provide source-level analysis.

| Mode | Example request |
| --- | --- |
| Quick | Audit this project quickly. What must I fix before launch? |
| Standard | Run a standard audit and verify critical workflows. |
| Deep | Deep audit of reliability, security, performance and recovery, using isolated tests. |
| Re-verify | Verify the previous findings against this new snapshot and check regressions. |

Quick is now the default, with targeted escalation only within the requested scope. Use **blind-only** for an assessment without docs or previous claims; otherwise blind discovery precedes claims verification. Set a scope or budget if needed. No automatic fixes or changes to the target project.

## What you get

A concise report in chat or a file, plus optional `findings.json` (evidence format 1.1), evidence artifacts and deep-audit checkpoints. A confirmed defect needs conclusive source proof or a reproducible test, not a suspicious line. [Example report](examples/REPORT.md) · [Current schema](independent-project-audit/references/findings-v1.1.schema.json) · [Legacy schema](independent-project-audit/references/findings.schema.json).

## Check your evidence and re-check a fix

The optional Python toolkit uses jsonschema. It reads files and checks report consistency; it never runs report-supplied commands.

```sh
python independent-project-audit/scripts/ipa.py validate audit/findings.json --project . --evidence audit
python independent-project-audit/scripts/ipa.py diff old.json new.json --project . --evidence audit
python independent-project-audit/scripts/ipa.py reverify old.json
```

Reverify creates a reviewable plan, not an automated test run. Missing findings are not fixed. Validation is not proof that an audit is factually correct. The older example report is retained as a fictional legacy example; see the format guide for new reports.

## Evidence, not hype

[Benchmark and measured results](evals/README.md) include the initial Opus 5.5 comparison (two small projects, one run per condition, file-path activation). Both conditions found all five planted Ledgerly defects. The skill produced deeper testing but consumed more time and tokens. This is not evidence of better detection across models. A subsequent independent Opus review compared 17 completed runs: plain 20/20, V1.0 17/20, V1.1 standard 20/20, V1.1 quick 8/8 on two fixtures. Standard cost ~1.6× plain tokens. See [independent results](evals/v1.1-review/README.md). V1.2 behavioral uplift and native activation remain unverified. The benchmark fixtures are deliberately vulnerable synthetic code; never deploy them.

Run deterministic package checks (Python 3.9+, Git; install test dependencies explicitly with `python -m pip install jsonschema==4.23.0 PyYAML==6.0.2`):

```sh
python3 -m unittest discover -s tests -v
python3 evals/seed-v2/tools/verify_ground_truth.py
python3 evals/seed-v2/tools/kit.py score evals/seed-v2/results/grading_v1.csv
```

See [contribution guide](CONTRIBUTING.md), [security policy](SECURITY.md) and [changelog](CHANGELOG.md). The skill's instructions cannot enforce sandbox permissions. Do not give an audit production credentials or unrestricted access to live systems.

MIT license. Baseline version: [V1.0.0 source](https://github.com/Safeer1877/independent-project-audit/tree/589f521fd22ddce6c87caef839a073cffd59cbe2).
