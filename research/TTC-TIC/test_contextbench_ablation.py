import unittest,math
from contextbench_ablation import potential,fixture,greedy,oracle,run,f1
class Ablation(unittest.TestCase):
    def test_acyclic(self):self.assertEqual(potential(.5,.6,None,"111",2),potential(.5,.6,None,"101",2))
    def test_interaction(self):self.assertAlmostEqual(potential(.5,.5,math.pi,"111",2)-potential(.5,.5,math.pi,"111",0),1)
    def test_oracle(self):
        f,g=fixture(1009,True);v,_=oracle(f,g)
        self.assertGreaterEqual(v,f1(greedy(f,"111",2)[0],g))
    def test_pilot(self):
        r=run(3);self.assertEqual(r["scenarios"],6);self.assertEqual(r["arm_executions"],54)
        self.assertEqual(r["summary"]["False"]["coupling_delta"],0)
