# Independent Project Audit (IPA)

**Version 1.0.0 — evidence-first engineering audit skill**

A portable, stack-neutral Agent Skills package for independent engineering assessment of SaaS, web/mobile/desktop apps, APIs, databases, infrastructure and other software projects. It discovers architecture and features, challenges existing assumptions, inspects executable behavior, runs controlled tests when available, measures performance and reports readiness. It is audit-only by default and does not grant tools or permissions.

## Install locally

Extract the entire ZIP. Run the following from the extracted `independent-project-audit-kit` directory on macOS/Linux (Python 3 required for the optional installer):

```sh
python3 install.py --global --agent both
```

This copies the complete skill to `~/.claude/skills/independent-project-audit/` and `~/.agents/skills/independent-project-audit/`. It refuses to overwrite either existing destination. Add `--dry-run` to inspect paths without writing. For Windows, use `py -3` instead of `python3` if that is your Python launcher.

To install only in a project:

```sh
python3 install.py --project /path/to/project --agent both
```

Choose `--agent claude` or `--agent codex` to install only one. Alternatively copy the `independent-project-audit` directory manually into `.claude/skills/` or `.agents/skills/` at the project root. For other Agent Skills clients, use their skill discovery directory or import process. Preserve the entire folder, including `references/` and `LICENSE.txt`. Do not copy only `SKILL.md` if references are expected.

## Invoke

Open the target project in a fresh agent session. For Claude Code:

```text
/independent-project-audit
```

For Codex CLI or IDE, select the skill from `/skills` or use:

```text
$independent-project-audit
```

Optional scope in natural language:

```text
Audit the entire current local project, including runtime tests where safely possible. Do not change application code.
```

```text
Audit only the offline synchronization and recovery subsystem, with a two-hour investigation budget.
```

```text
Run a source-only independent engineering audit of this repository. No execution or changes.
```

For assistants without native skill support, give the agent the complete skill folder and ask it to read SKILL.md and the referenced methodology files, then apply them to the target project. Actual execution requires repository/runtime tools; a chat-only model can only assess supplied evidence.

## Outputs and safety

The skill writes an evidence-based local report bundle with a feature matrix, coverage ledger, findings, measurements, scorecard, launch decision and prioritized roadmap. For a truly blind audit, use a fresh session without prior audit findings. It does not use project documentation or comments as proof. Necessary operational agent instructions still apply. Use synthetic data and disposable test environments. Production changes, load tests against live services and remediation are outside the default scope. If a test cannot be safely performed, the skill reports the limitation instead of guessing.

This is a prompt-based workflow, not an autonomous security scanner, formal verification system or guarantee of safe behavior. Review permissions and commands. Audit quality depends on the model, tools, project and evidence. No external services or credentials are needed to install it.

## Package

- `independent-project-audit/SKILL.md` — main portable workflow.
- `independent-project-audit/references/` — engineering lenses, controlled testing/measurement, reporting/scoring.
- `install.py` — optional local copy installer.
- `evals/cases.md` — suggested independent behavior evaluation cases (not executed).

The skill is MIT licensed, allowing reuse, modification and redistribution with the license notice. This license applies to the skill only, not to software it audits. No private project code, previous audit findings, or project credentials are included.

Format and installation references (checked December 2026):
- https://agentskills.io/specification
- https://code.claude.com/docs/en/skills
- https://learn.chatgpt.com/docs/build-skills
