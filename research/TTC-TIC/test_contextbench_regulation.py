import unittest
from contextbench_regulation import regulate
from contextbench_phase import Cycle
class ByteTokenizer:
    def encode(self,text,**kw):return list(text.encode("utf-8"))
class Regulation(unittest.TestCase):
    def setUp(self):
        self.docs={"a":"invoice","b":"tax","c":"noise","bad":"invoice tax"}
        self.deps={"a":["b"],"b":[],"c":[],"bad":[]}
        self.v={"a":"v1","b":"v1","c":"v1","bad":"v2"}
    def run_case(self,**kw):
        p=dict(query="invoice tax",docs=self.docs,deps=self.deps,version="v1",versions=self.v,required=[],tokenizer=ByteTokenizer(),max_files=3,max_tokens=200)
        p.update(kw);return regulate(**p)
    def test_bootstrap(self):
        r=self.run_case();self.assertEqual(r["paths"],["a","b"])
        self.assertEqual(r["trace"][0]["action"],"bootstrap");self.assertIsNone(r["trace"][0]["gain"])
        self.assertGreater(r["trace"][1]["gain"],0)
    def test_budget(self):
        r=self.run_case(max_tokens=40)
        self.assertLessEqual(r["tokens"],40)
        self.assertTrue(all(t["tokens"]<=40 for t in r["trace"]))
    def test_required(self):self.assertEqual(self.run_case(required=["a"],max_files=0)["status"],"Infeasible")
    def test_version(self):self.assertEqual(self.run_case(seed=["bad"])["status"],"Blocked")
    def test_unknown(self):self.assertEqual(self.run_case(deps={})["status"],"Abstained")
    def test_phase_wait(self):
        r=self.run_case(cycle=Cycle("fixture",2,0,"v1"),target=0,windows={p:[1] for p in self.docs})
        self.assertEqual(r["trace"][0]["action"],"wait");self.assertEqual(r["trace"][1]["action"],"bootstrap")
    def test_no_cycle_k(self):self.assertEqual(self.run_case(k=0),self.run_case(k=4))
    def test_deterministic(self):self.assertEqual(self.run_case(),self.run_case(docs=dict(reversed(list(self.docs.items())))))
    def test_horizon(self):self.assertEqual(self.run_case(horizon=0)["reason"],"horizon")
    def test_bad_budget(self):
        with self.assertRaises(ValueError):self.run_case(max_tokens=-1)
    def test_no_gain(self):self.assertEqual(self.run_case(seed=["a","b"])["reason"],"no_positive_gain")
    def test_initial_window(self):self.assertEqual(self.run_case(seed=["a"],cycle=Cycle("fixture",2,0,"v1"),target=0,windows={p:[1] for p in self.docs})["status"],"Blocked")
