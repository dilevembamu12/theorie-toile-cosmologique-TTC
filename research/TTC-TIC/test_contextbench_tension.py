import unittest
from contextbench_tension import profile,select
class Tension(unittest.TestCase):
    def setUp(self):self.d={"a.py":"invoice tax","b.py":"payment","c.py":"flowers"}
    def test_initial(self):self.assertEqual(profile("invoice tax",self.d,[])["information"]["value"],1)
    def test_covered(self):self.assertEqual(profile("invoice tax",self.d,["a.py"])["information"]["value"],0)
    def test_unknown(self):self.assertIsNone(profile("invoice",self.d,[])["epistemic"]["value"])
    def test_na(self):self.assertEqual(profile("",self.d,[])["information"]["status"],"NA")
    def test_monotone(self):
        r=select("invoice tax payment",self.d,3)
        self.assertEqual(r["paths"],["a.py","b.py"])
        v=[x["information"]["value"] for x in r["trace"]]
        self.assertEqual(v,sorted(v,reverse=True))
    def test_guard(self):
        self.assertEqual(profile("invoice",self.d,["a.py"],["b.py"])["contract"]["status"],"FAIL")
        self.assertEqual(select("invoice",self.d,0,["b.py"])["status"],"Infeasible")
        self.assertEqual(select("invoice",self.d,1,["b.py"])["paths"],["b.py"])
    def test_deterministic(self):self.assertEqual(select("invoice",self.d,2),select("invoice",dict(reversed(list(self.d.items()))),2))
    def test_invalid(self):
        with self.assertRaises(ValueError):select("x",self.d,-1)
        with self.assertRaises(ValueError):profile("x",self.d,["absent"])
