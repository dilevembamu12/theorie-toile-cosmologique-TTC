import unittest
from contextbench_regulator_calibration import GRID,select,predict,evaluate,rankings
from contextbench_regulator_fixtures import generate
class Calibration(unittest.TestCase):
    def test_grid(self):self.assertEqual(len(set(GRID)),48)
    def test_select(self):
        a={"params":[1,0,0],"metrics":{"f1":.5,"bytes":50}}
        b={"params":[0,1,0],"metrics":{"f1":.5,"bytes":40}}
        self.assertEqual(select([a,b]),b)
    def test_development_only(self):
        for family in ("missing","periodic","complementarity"):
            p,g=generate("development",family,0)
            r=rankings(p,[1.,0.],{x:[1.,0.] for x in p["docs"]})
            for m in ("fixed","adaptive"):
                for policy in ("fill","lexical_stop"):
                    v=evaluate(p,g,predict(p,r,m,(1.,1.,.25),policy))
                    self.assertTrue(0<=v["f1"]<=1)
