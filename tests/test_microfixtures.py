import importlib.util
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1] / 'evals/cases'
def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name+'.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
class GroundTruth(unittest.TestCase):
    def test_replay(self):
        l=module('replay').Ledger(); l.credit('one', 5); l.credit('one', 5)
        self.assertEqual(l.total, 10) # planted defect, expected correct behavior 5
    def test_ownership_allowed(self):
        self.assertEqual(module('ownership').route('a',1),(200,'alpha'))
    def test_ownership_denied(self):
        self.assertEqual(module('ownership').route('a',2),(403,None))
    def test_claims(self):
        self.assertEqual(module('claims').parse(['-1','0','2']),[2]) # refutes stated contract
    def test_healthy(self):
        data=[0,3,0,1]; self.assertEqual(module('healthy').dedupe(data),[0,3,1]); self.assertEqual(data,[0,3,0,1])
