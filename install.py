#!/usr/bin/env python3
"""Offline skill installation; explicit upgrade/uninstall preserve the old copy."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile
import uuid

NAME = "independent-project-audit"
SOURCE = Path(__file__).resolve().parent / NAME


def recognized(target):
    marker = target / "SKILL.md"
    if not target.is_dir() or target.is_symlink() or marker.is_symlink() or not marker.is_file():
        return False
    try:
        header = marker.read_text(encoding="utf-8").split("---", 2)
        return len(header) == 3 and ("name: " + NAME) in header[1].splitlines()
    except (OSError, UnicodeError):
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--agent", choices=("claude", "codex", "both"), default="both")
    scope = p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--global", dest="global_scope", action="store_true")
    scope.add_argument("--project", type=Path)
    action = p.add_mutually_exclusive_group()
    action.add_argument("--upgrade", action="store_true")
    action.add_argument("--uninstall", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    root = Path.home().resolve() if args.global_scope else args.project.expanduser().resolve()
    if not root.is_dir():
        p.error("Project directory does not exist")
    if not args.uninstall and not recognized(SOURCE):
        p.error("Bundled skill is missing or unrecognized")
    agents = ("claude", "codex") if args.agent == "both" else (args.agent,)
    destinations = [root / (".claude" if a == "claude" else ".agents") / "skills" / NAME for a in agents]
    backup_paths = []
    for dest in destinations:
        # Refuse symlink/junction chains to avoid modifying unexpected destinations.
        home = dest.parent.parent
        backup_root = home / "skill-backups" / NAME
        parents = (home, dest.parent, backup_root.parent, backup_root)
        if any(x.is_symlink() or getattr(x, "is_junction", lambda: False)() for x in (*parents, dest)):
            print("Refusing linked install or backup path: " + str(dest), file=sys.stderr)
            return 1
        occupied = dest.exists()
        if args.upgrade or args.uninstall:
            if not occupied or not recognized(dest):
                print("Refusing to move a missing/unrecognized skill: " + str(dest), file=sys.stderr)
                return 1
        elif occupied:
            print("Refusing to overwrite an installed skill: " + str(dest), file=sys.stderr)
            return 1
        backup = backup_root / uuid.uuid4().hex if occupied else None
        backup_paths.append(backup)
        print(("Uninstall " if args.uninstall else "Upgrade " if args.upgrade else "Install ") + str(dest))
        if backup:
            print("Preserve previous copy at: " + str(backup))
    if args.dry_run:
        return 0
    completed = []
    try:
        for dest, backup in zip(destinations, backup_paths):
            dest.parent.mkdir(parents=True, exist_ok=True)
            if backup:
                backup.parent.mkdir(parents=True, exist_ok=True)
            if args.uninstall:
                dest.rename(backup)
                completed.append(str(dest))
                continue
            # Prepare the new copy on the destination filesystem before touching old data.
            with tempfile.TemporaryDirectory(prefix=".ipa-stage-", dir=dest.parent) as tmp:
                staged = Path(tmp) / NAME
                shutil.copytree(SOURCE, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                if backup:
                    dest.rename(backup)
                try:
                    if dest.exists() or dest.is_symlink():
                        raise FileExistsError("destination changed during installation")
                    staged.rename(dest)
                except OSError:
                    if backup and not dest.exists() and not dest.is_symlink():
                        backup.rename(dest)
                    raise
            completed.append(str(dest))
    except OSError as exc:
        print("Installation stopped: " + str(exc), file=sys.stderr)
        print("Completed destinations: " + ", ".join(completed), file=sys.stderr)
        print("Any preserved copies are at the printed backup paths.", file=sys.stderr)
        return 1
    print("Complete. Start or restart your agent. No backups were deleted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
