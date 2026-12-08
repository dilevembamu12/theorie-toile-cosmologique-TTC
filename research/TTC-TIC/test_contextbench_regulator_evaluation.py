import unittest
from contextbench_regulator_evaluation import compare,load_freeze
from contextbench_regulator_calibration import rankings
from contextbench_regulator_fixtures import generate
class Evaluation(unittest.TestCase):
    def test_frozen(self):
        f,h=load_freeze();self.assertEqual(len(h),64)
        self.assertEqual(f["selections"]["fixed/fill"]["params"],[0,0,.25])
    def test_development(self):
        f,_=load_freeze()
        for family in ("periodic","missing","complementarity"):
            p,g=generate("development",family,0)
            r=rankings(p,[1.,0.],{x:[1.,0.] for x in p["docs"]})
            a=compare(p,g,r,f);self.assertEqual(len(a),24)
            for x in a.values():self.assertTrue(0<=x["metrics"]["f1"]<=1)
