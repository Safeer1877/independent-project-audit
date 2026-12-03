#!/usr/bin/env python3
"""Copy the bundled skill to Claude Code and/or Codex. No network or overwrites."""
import argparse
from pathlib import Path
import shutil
import sys

NAME = "independent-project-audit"
SOURCE = Path(__file__).resolve().parent / NAME


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=("claude", "codex", "both"), default="both")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--global", dest="global_scope", action="store_true", help="Install for the current user in all local projects")
    scope.add_argument("--project", type=Path, help="Install in an existing project directory")
    parser.add_argument("--dry-run", action="store_true", help="Show destinations without writing")
    args = parser.parse_args()
    root = Path.home() if args.global_scope else args.project.expanduser().resolve()
    if not root.is_dir():
        parser.error(f"Directory does not exist: {root}")
    if not (SOURCE / "SKILL.md").is_file():
        parser.error("Bundled SKILL.md is missing; extract the complete archive first")
    agents = ("claude", "codex") if args.agent == "both" else (args.agent,)
    destinations = [root / (".claude" if agent == "claude" else ".agents") / "skills" / NAME for agent in agents]
    for target in destinations:
        print(f"{SOURCE} -> {target}")
    occupied = [p for p in destinations if p.exists() or p.is_symlink()]
    if occupied:
        print("Refusing to overwrite an installed skill. Review and move it yourself before reinstalling:", file=sys.stderr)
        for p in occupied:
            print(p, file=sys.stderr)
        return 1
    if args.dry_run:
        return 0
    for target in destinations:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SOURCE, target)
        print(f"Installed: {target}")
    print("Start or restart your agent and invoke the skill from your project root.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
