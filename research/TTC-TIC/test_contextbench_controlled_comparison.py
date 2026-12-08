import unittest
from contextbench_ablation import fixture
from contextbench_controlled_comparison import compare
class Controlled(unittest.TestCase):
    def test_caps(self):
        for cyc in (False,True):
            f,g=fixture(1009,cyc)
            for n in (1,2,3):
                f["max_files"]=n;f["max_tokens"]=100
                r=compare(f,g,[1.,0.],{p:[1.,0.] for p in f["docs"]})
                self.assertEqual(len(r),9)
                for a in r.values():
                    self.assertLessEqual(a["bytes"],100)
                    self.assertLessEqual(len(a["paths"]),n)
                    self.assertTrue(all(f["versions"][p]=="v1" for p in a["paths"]))
                if not cyc:self.assertEqual(r["ttc111"],r["ttc111-k0"])
