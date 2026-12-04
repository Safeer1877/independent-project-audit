import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
NAME = "independent-project-audit"

class InstallerLifecycle(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.target = self.root / ".claude" / "skills" / NAME
        self.backup = self.root / ".claude" / "skill-backups" / NAME
        self.args = [sys.executable, str(ROOT / "install.py"), "--project", str(self.root), "--agent", "claude"]
    def run_install(self, *extra):
        return subprocess.run(self.args + list(extra), capture_output=True, text=True)
    def test_backup_upgrade_uninstall(self):
        self.assertEqual(self.run_install().returncode, 0)
        (self.target / "local-edit.txt").write_text("preserve", encoding="utf-8")
        self.assertEqual(self.run_install("--upgrade", "--dry-run").returncode, 0)
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.run_install("--upgrade").returncode, 0)
        self.assertFalse((self.target / "local-edit.txt").exists())
        copies = list(self.backup.glob("*/local-edit.txt"))
        self.assertEqual(len(copies), 1)
        self.assertEqual(copies[0].read_text(encoding="utf-8"), "preserve")
        self.assertEqual(self.run_install("--uninstall").returncode, 0)
        self.assertFalse(self.target.exists())
        self.assertEqual(len(list(self.backup.glob("*/SKILL.md"))), 2)
    def test_unrecognized_install_is_not_moved(self):
        self.target.mkdir(parents=True)
        (self.target / "personal.txt").write_text("keep", encoding="utf-8")
        self.assertNotEqual(self.run_install("--upgrade").returncode, 0)
        self.assertNotEqual(self.run_install("--uninstall").returncode, 0)
        self.assertTrue((self.target / "personal.txt").exists())
    def test_missing_install_not_uninstalled(self):
        self.assertNotEqual(self.run_install("--uninstall").returncode, 0)
        self.assertFalse(self.backup.exists())

if __name__ == "__main__":
    unittest.main()
