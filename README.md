# Independent Project Audit

**A software audit you can verify.** Find out whether your application really works, is secure and reliable, uses resources efficiently, and is ready for real users—especially when AI helped build it.

**Experimental v1.1.0.** Free, MIT-licensed Agent Skill. Not a security certification, scanner or guarantee. It guides an AI reviewer; actual quality depends on model, tools, scope, permissions and evidence.

## Install

```sh
git clone https://github.com/Safeer1877/independent-project-audit.git
cd independent-project-audit
python3 install.py --global --agent both
```

Or copy `independent-project-audit/` to your agent's supported skills directory. Claude Code: `~/.claude/skills/`; Codex: `~/.agents/skills/`. The installer also supports `--project /path/to/project`, `--agent claude|codex|both`, and `--dry-run`, and refuses overwrites. To upgrade, move your existing skill to a backup and rerun; to remove, delete only the installed skill folder after reviewing it. Use a trusted pinned commit for reproducibility. For another Agent Skills host, follow its own installation conventions. Native activation on Claude Code/Codex has not yet been independently evaluated.

Open the project, then invoke `/independent-project-audit` (Claude Code) or `$independent-project-audit` (Codex). Other assistants can read `SKILL.md` and referenced files. Chat-only agents may only provide source-level analysis.

| Mode | Example request |
| --- | --- |
| Quick | Audit this project quickly. What must I fix before launch? |
| Standard | Independently audit this project and verify critical workflows. |
| Deep | Deep audit of reliability, security, performance and recovery, using isolated tests. |
| Re-verify | Verify the previous findings against this new snapshot and check regressions. |

Use **blind-only** for an assessment without docs or previous claims; otherwise blind discovery precedes claims verification. Set a scope or budget if needed. No automatic fixes or changes to the target project.

## What you get

`REPORT.md`: plain-language verdict, strongest features, fix-first list, coverage, unknowns and evidence. `findings.json`: experimental machine-readable findings, claims and readiness; `evidence/` and `CHECKPOINT.md` as needed. A confirmed defect needs conclusive source proof or a reproducible test, not a suspicious line. [Example report](examples/REPORT.md) · [Schema](independent-project-audit/references/findings.schema.json).

## Evidence, not hype

[Benchmark and measured results](evals/README.md) include the initial Opus 5.5 comparison (two small projects, one run per condition, file-path activation). Both conditions found all five planted Ledgerly defects. The skill produced deeper testing but consumed more time and tokens. This is not evidence of better detection across models. V1.1's behavioral uplift and native activation remain unverified. The benchmark fixtures are deliberately vulnerable synthetic code; never deploy them.

Run deterministic package checks (Python 3.9+, Git; JSON Schema tests require `jsonschema`):

```sh
python3 -m unittest discover -s tests -v
python3 evals/seed-v2/tools/verify_ground_truth.py
python3 evals/seed-v2/tools/kit.py score evals/seed-v2/results/grading_v1.csv
```

See [contribution guide](CONTRIBUTING.md), [security policy](SECURITY.md) and [changelog](CHANGELOG.md). The skill's instructions cannot enforce sandbox permissions. Do not give an audit production credentials or unrestricted access to live systems.

MIT license. Baseline version: [V1.0.0 source](https://github.com/Safeer1877/independent-project-audit/tree/589f521fd22ddce6c87caef839a073cffd59cbe2).
