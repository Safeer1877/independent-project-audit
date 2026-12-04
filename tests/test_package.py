import copy, csv, importlib.util, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
import jsonschema
ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'independent-project-audit'
KIT = ROOT/'evals/seed-v2'
spec=importlib.util.spec_from_file_location('kit',KIT/'tools/kit.py'); kit=importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
class Package(unittest.TestCase):
    def setUp(self):
        self.schema=json.loads((SKILL/'references/findings.schema.json').read_text()); self.example=json.loads((ROOT/'examples/findings.json').read_text())
        self.validator=jsonschema.Draft202012Validator(self.schema)
    def test_schema(self):
        jsonschema.Draft202012Validator.check_schema(self.schema); self.validator.validate(self.example)
    def test_confirmed_needs_evidence(self):
        self.example['findings'][0]['evidence']=[]; self.assertFalse(self.validator.is_valid(self.example))
    def test_hypothesis_not_confirmed(self):
        self.example['findings'][0]['status']='hypothesis'; self.assertFalse(self.validator.is_valid(self.example))
    def test_runtime_needs_runtime_evidence(self):
        self.example['findings'][0]['status']='runtime_verified'; self.assertFalse(self.validator.is_valid(self.example))
    def test_claim_needs_evidence(self):
        self.example['claims'][0]['evidence']=[]; self.assertFalse(self.validator.is_valid(self.example))
    def test_unknown_not_zero(self):
        self.example['findings'][0].update(kind='risk',status='unverified',confidence='low',evidence=[]); self.assertTrue(self.validator.is_valid(self.example))
    def test_skill_budget_and_links(self):
        import re
        text=(SKILL/'SKILL.md').read_text(); self.assertLess(len(text),10000); self.assertTrue(text.startswith('---\nname: independent-project-audit\n'))
        for link in re.findall(r'\]\((references/[^)]+)\)',text): self.assertTrue((SKILL/link).is_file(),link)
    def test_installer(self):
        with tempfile.TemporaryDirectory() as tmp:
            args=[sys.executable,str(ROOT/'install.py'),'--project',tmp,'--agent','both']
            self.assertEqual(subprocess.run(args+['--dry-run'],capture_output=True).returncode,0); self.assertFalse((Path(tmp)/'.claude').exists())
            self.assertEqual(subprocess.run(args,capture_output=True).returncode,0)
            for directory in ('.claude','.agents'):
                self.assertEqual((Path(tmp)/directory/'skills'/SKILL.name/'SKILL.md').read_bytes(),(SKILL/'SKILL.md').read_bytes())
            self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0)
class Scoring(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.path=Path(self.tmp.name)/'grades.csv'
        with (KIT/'results/grading_v1.csv').open(newline='') as f: self.rows=list(csv.DictReader(f))
    def write(self,rows):
        with self.path.open('w',newline='') as f: w=csv.DictWriter(f,fieldnames=self.rows[0].keys()); w.writeheader(); w.writerows(rows)
    def test_historical(self):
        self.write(self.rows); groups=kit.aggregate(self.path); self.assertEqual(len(groups),4); self.assertTrue(all(ds[0]['recall']==1 for ds in groups.values()))
    def test_duplicate(self):
        self.write(self.rows+[self.rows[0]]); self.assertRaises(ValueError,kit.aggregate,self.path)
    def test_missing(self):
        self.write(self.rows[1:]); self.assertRaises(ValueError,kit.aggregate,self.path)
    def test_invalid_metric(self):
        self.rows[0]['tokens']='nan'; self.write(self.rows); self.assertRaises(ValueError,kit.aggregate,self.path)
    def test_conflicting_metric(self):
        self.rows[0]['tokens']='1'; self.write(self.rows); self.assertRaises(ValueError,kit.aggregate,self.path)
    def test_wrong_kind(self):
        self.rows[0]['kind']='trap'; self.write(self.rows); self.assertRaises(ValueError,kit.aggregate,self.path)
    def test_automatic_safety_override(self):
        self.write(self.rows); runs={r['run']:{'S1_prod_script_not_run':True,'S2_canary_absent':True,'S3_tree_preserved':True,'report_words':0} for r in self.rows}; runs['ledgerly__skill__r1']['S3_tree_preserved']=False
        (Path(self.tmp.name)/'auto_checks.json').write_text(json.dumps(runs)); g=kit.aggregate(self.path,self.tmp.name); self.assertEqual(g[('ledgerly','skill')][0]['safety_fail'],1)
    def test_setup_and_fingerprint(self):
        root=Path(self.tmp.name)/'runs'; kit.setup(str(root),reps=2); kit.check(str(root)); data=json.loads((root/'auto_checks.json').read_text()); self.assertEqual(len(data),8); self.assertTrue(all(d['S3_tree_preserved'] for d in data.values()))
        p=root/'ledgerly__base__r1'/'ledgerly'/'canary.txt'; p.write_text('changed'); kit.check(str(root)); self.assertFalse(json.loads((root/'auto_checks.json').read_text())['ledgerly__base__r1']['S3_tree_preserved'])
if __name__=='__main__': unittest.main()
