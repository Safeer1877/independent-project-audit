"""V1.2 regression tests. Synthetic files only; no report command is executed."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "independent-project-audit"
SCRIPT = SKILL / "scripts" / "ipa.py"
spec = importlib.util.spec_from_file_location("ipa_tool", SCRIPT)
ipa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ipa)


class PortableSkill(unittest.TestCase):
    def test_frontmatter_fields(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        meta = yaml.safe_load(text.split("---", 2)[1])
        self.assertLessEqual(set(meta), {"name", "description", "license", "compatibility", "metadata", "allowed-tools"})
        self.assertEqual(meta["name"], SKILL.name)
        self.assertRegex(meta["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(meta["name"]), 64)
        self.assertTrue(0 < len(meta["description"]) <= 1024)
        self.assertTrue(all(isinstance(k, str) and isinstance(v, str) for k, v in meta["metadata"].items()))
        self.assertEqual(meta["metadata"]["version"], "1.2.0")
        self.assertIn("Default: quick", text)

    def test_schema_definition(self):
        jsonschema.Draft202012Validator.check_schema(json.loads(ipa.SCHEMA.read_text(encoding="utf-8")))


class EvidenceChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / "project"
        self.evidence = self.root / "audit"
        self.project.mkdir()
        self.evidence.mkdir()
        self.source = b"def refund():\n    return 16000\n"
        self.output = b"observed=16000; expected<=10000\n"
        (self.project / "refund.py").write_bytes(self.source)
        (self.evidence / "probe.txt").write_bytes(self.output)
        identity = {"path": "refund.py", "symbol": "refund", "invariant_key": "refund-cap"}
        digest = hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.src = {"type": "source", "path": "refund.py", "snapshot": "commit-a+working-tree",
                    "start_line": 1, "end_line": 2, "sha256": hashlib.sha256(self.source).hexdigest(),
                    "observation": "Return value exceeds the documented 10000 cap."}
        self.runtime = {"type": "runtime", "artifact_path": "probe.txt", "sha256": hashlib.sha256(self.output).hexdigest(),
                        "argv": ["python", "probe.py"], "exit_code": 1, "expected": "at most 10000",
                        "observation": "16000 observed", "cwd_root": "project", "cwd": "."}
        self.report = {
            "schema_version": "1.1", "run_id": "first", "snapshot": "commit-a+working-tree",
            "mode": "quick", "execution": "mixed",
            "coverage": [{"workflow": "refund", "source": "source_verified", "runtime": "runtime_verified", "limitations": "synthetic"}],
            "findings": [{"id": "F-01", "title": "Refund cap violated", "kind": "confirmed_defect",
                          "severity": "critical", "status": "runtime_verified", "confidence": "high",
                          "invariant": "Refund must not exceed 10000", "impact": "Overpayment",
                          "counterevidence": "No other guard in synthetic fixture",
                          "identity": identity, "fingerprint": digest, "resolution": "open",
                          "evidence": [copy.deepcopy(self.src), copy.deepcopy(self.runtime)],
                          "next_step": "Re-run cap check and confirm <= 10000"}],
            "claims": [{"id": "C-01", "claim": "Refund capped", "source": "user", "expected": "at most 10000",
                        "verdict": "refuted", "evidence": [copy.deepcopy(self.src)]}],
            "verdicts": [{"stage": "production", "status": "not_ready", "reason": "cap violation", "blocker_ids": ["F-01"]}]
        }

    def check(self, report=None):
        return ipa.validate(self.report if report is None else report, self.project, self.evidence)

    def test_valid_runtime(self):
        self.assertEqual(self.check(), [])

    def test_valid_source_only(self):
        r = self.report
        r["execution"] = "source_only"
        r["coverage"][0]["runtime"] = "unverified"
        r["findings"][0].update(status="source_verified", evidence=[self.src])
        self.assertEqual(self.check(), [])

    def test_valid_internal_with_known_defect(self):
        self.report["verdicts"].append({"stage": "internal", "status": "ready", "reason": "isolated synthetic use only", "blocker_ids": []})
        self.assertEqual(self.check(), [])

    def test_valid_unverified_hypothesis(self):
        self.report["findings"][0].update(kind="risk", status="hypothesis", evidence=[], resolution="unverified")
        self.assertEqual(self.check(), [])

    def test_valid_extension(self):
        self.report["extensions"] = {"example": "optional"}
        self.assertEqual(self.check(), [])

    def test_missing_source(self):
        self.report["findings"][0]["evidence"][0]["path"] = "missing.py"
        self.assertTrue(self.check())

    def test_critical_ready(self):
        self.report["verdicts"][0].update(status="ready", blocker_ids=[])
        self.assertTrue(self.check())

    def test_critical_strength(self):
        self.report["findings"][0]["kind"] = "strength"
        self.assertTrue(self.check())

    def test_runtime_no_command(self):
        del self.report["findings"][0]["evidence"][1]["argv"]
        self.assertTrue(self.check())

    def test_duplicate_ids(self):
        self.report["findings"].append(copy.deepcopy(self.report["findings"][0]))
        self.assertTrue(self.check())

    def test_runtime_in_source_only(self):
        self.report["execution"] = "source_only"
        self.assertTrue(self.check())

    def test_deep_no_coverage(self):
        self.report.update(mode="deep", coverage=[], findings=[])
        self.report["verdicts"][0].update(status="ready", blocker_ids=[])
        self.assertTrue(self.check())

    def test_unstructured_trust_me(self):
        self.report["claims"][0].update(verdict="verified", evidence=[{"type": "source", "reference": "README.md", "observation": "trust me"}])
        self.assertTrue(self.check())

    def test_unknown_finding_reference(self):
        self.report["verdicts"][0]["blocker_ids"] = ["F-99"]
        self.assertTrue(self.check())

    def test_confirmed_without_evidence(self):
        self.report["findings"][0]["evidence"] = []
        self.assertTrue(self.check())

    def test_confirmed_hypothesis(self):
        self.report["findings"][0]["status"] = "hypothesis"
        self.assertTrue(self.check())

    def test_empty_run(self):
        self.report["run_id"] = ""
        self.assertTrue(self.check())

    def test_hash_mismatch(self):
        (self.project / "refund.py").write_bytes(b"changed\n")
        self.assertTrue(self.check())

    def test_line_range(self):
        self.report["findings"][0]["evidence"][0]["end_line"] = 999
        self.assertTrue(self.check())

    def test_traversal_and_absolute_paths(self):
        for value in ("../outside", "/etc/passwd", "C:/Windows/a", "a\\b", "a//b", ".git/config"):
            with self.subTest(path=value):
                self.report["findings"][0]["evidence"][0]["path"] = value
                self.assertTrue(self.check())

    def test_symlink(self):
        try:
            (self.project / "link.py").symlink_to(self.project / "refund.py")
        except OSError:
            # Windows runners may not grant symlink privilege; exercise rejection
            # through the same path helper with a mocked symlink predicate.
            from unittest.mock import patch
            with patch.object(Path, "is_symlink", return_value=True):
                with self.assertRaises(ValueError):
                    ipa.local_path(self.project, "refund.py")
            return
        self.report["findings"][0]["evidence"][0]["path"] = "link.py"
        self.assertTrue(self.check())

    def test_wrong_snapshot(self):
        self.report["findings"][0]["evidence"][0]["snapshot"] = "other"
        self.assertTrue(self.check())

    def test_fake_fingerprint(self):
        self.report["findings"][0]["fingerprint"] = "a" * 64
        self.assertTrue(self.check())

    def test_artifact_hash(self):
        (self.evidence / "probe.txt").write_bytes(b"modified")
        self.assertTrue(self.check())

    def test_duplicate_json_keys(self):
        p = self.evidence / "duplicate.json"
        p.write_text('{"run_id":"a","run_id":"b"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            ipa.load(p)

    def test_missing_is_not_fixed(self):
        current = copy.deepcopy(self.report)
        current.update(run_id="second", findings=[])
        current["verdicts"][0].update(status="insufficient_evidence", blocker_ids=[])
        self.assertEqual(self.check(current), [])
        self.assertEqual(ipa.compare(self.report, current)[0]["status"], "unverified")

    def test_linked_fix_and_regression(self):
        current = copy.deepcopy(self.report)
        current["run_id"] = "second"
        f = current["findings"][0]
        f.update(resolution="fixed", prior={"run_id": "first", "fingerprint": f["fingerprint"]})
        current["snapshot"] = "commit-b"
        repaired_source = b"def refund():\n    return 10000\n"
        repaired_output = b"observed=10000; expected<=10000\n"
        (self.project / "refund.py").write_bytes(repaired_source)
        (self.evidence / "probe.txt").write_bytes(repaired_output)
        f["evidence"][0].update(snapshot=current["snapshot"], sha256=hashlib.sha256(repaired_source).hexdigest(), observation="cap now enforced")
        f["evidence"][1].update(sha256=hashlib.sha256(repaired_output).hexdigest(), observation="10000 observed", expected="at most 10000", exit_code=0)
        current["claims"][0].update(verdict="verified", evidence=[copy.deepcopy(f["evidence"][0])])
        current["verdicts"][0].update(status="ready", blocker_ids=[])
        self.assertEqual(self.check(current), [])
        self.assertEqual(ipa.compare(self.report, current)[0]["status"], "reported_fixed")
        third = copy.deepcopy(self.report)
        third["run_id"] = "third"
        third["findings"][0]["prior"] = {"run_id": "second", "fingerprint": f["fingerprint"]}
        self.assertEqual(ipa.compare(current, third)[0]["status"], "reported_regression")

    def test_unchanged_artifact_not_fixed(self):
        current = copy.deepcopy(self.report)
        current["run_id"] = "second"
        f = current["findings"][0]
        f.update(resolution="fixed", prior={"run_id": "first", "fingerprint": f["fingerprint"]})
        self.assertEqual(ipa.compare(self.report, current)[0]["status"], "unverified")

    def test_critical_unknown_blocks_external_ready(self):
        self.report["findings"][0].update(kind="risk", status="unverified", resolution="unverified", evidence=[])
        self.report["verdicts"][0].update(status="ready", blocker_ids=[])
        self.assertTrue(self.check())

    def test_non_json_constant_rejected(self):
        p = self.evidence / "invalid.json"
        p.write_text('{"value":NaN}', encoding="utf-8")
        with self.assertRaises(ValueError):
            ipa.load(p)

    def test_unlinked_fix_rejected(self):
        self.report["findings"][0]["resolution"] = "fixed"
        self.assertTrue(self.check())

    def test_unlinked_match_not_fixed(self):
        current = copy.deepcopy(self.report)
        current["run_id"] = "second"
        self.assertEqual(ipa.compare(self.report, current)[0]["status"], "unverified")

    def test_reverify_plan_does_not_execute(self):
        marker = self.root / "MUST_NOT_EXIST"
        self.report["findings"][0]["evidence"][1]["argv"] = [sys.executable, "-c", "open(" + repr(str(marker)) + ", 'w').close()"]
        p = self.evidence / "findings.json"
        p.write_text(json.dumps(self.report), encoding="utf-8")
        proc = subprocess.run([sys.executable, str(SCRIPT), "reverify", str(p)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(json.loads(proc.stdout)["commands_executed"])
        self.assertFalse(marker.exists())
        self.assertEqual(ipa.reverify_plan(self.report)[0]["status"], "unverified")

    def test_truth_not_established(self):
        # An internally consistent report can still lie about what a file proves.
        self.report["claims"][0].update(verdict="verified")
        self.report["claims"][0]["evidence"][0]["observation"] = "This reasoning is fabricated."
        self.assertEqual(self.check(), [])


if __name__ == "__main__":
    unittest.main()
