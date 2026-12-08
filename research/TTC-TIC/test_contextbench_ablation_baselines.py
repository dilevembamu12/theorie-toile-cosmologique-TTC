import unittest
from contextbench_ablation import fixture,cost
from contextbench_ablation_baselines import compare,choose
class Comparators(unittest.TestCase):
    def test_all_arms(self):
        f,g=fixture(1009,True);v={p:[1.,0.] for p in f["docs"]}
        r=compare(f,g,[1.,0.],v)
        self.assertEqual(len(r),9)
        for a in r.values():self.assertLessEqual(a["bytes"],160)
    def test_guard(self):
        f,g=fixture(1009,False)
        s,_=choose(f,sorted(f["docs"]))
        self.assertTrue(all(f["versions"][p]=="v1" for p in s))
        self.assertLessEqual(cost(f,s),160)
