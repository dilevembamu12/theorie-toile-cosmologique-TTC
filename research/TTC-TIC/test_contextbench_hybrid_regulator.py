import unittest
from contextbench_hybrid_regulator import relevance,acquisition_score,regulate
from contextbench_phase import Cycle
class Bytes:
    def encode(self,text,**kwargs):return list(text.encode())
class Hybrid(unittest.TestCase):
    def setUp(self):
        self.docs={"a":"invoice","b":"tax","c":"noise","bad":"invoice tax"}
        self.deps={"a":["b"],"b":[],"c":[],"bad":[]}
        self.versions={"a":"v1","b":"v1","c":"v1","bad":"v2"}
    def case(self,**kw):
        p=dict(query="invoice tax",docs=self.docs,rankings=[["bad","a","b","c"]],deps=self.deps,version="v1",versions=self.versions,required=[],tokenizer=Bytes(),max_files=3,max_tokens=200)
        p.update(kw);return regulate(**p)
    def test_fusion(self):
        self.assertEqual(relevance({"a":"","b":""},[["a","b"],["b","a"]]),{"a":.5,"b":.5})
        self.assertEqual(relevance({"a":""},[["a"]]),{"a":1.})
        with self.assertRaises(ValueError):relevance(self.docs,[["a"]])
    def test_formula(self):
        a={"x":.8,"c":.6,"x_status":"Known","c_status":"Known"}
        b={"x":.5,"c":.4,"x_status":"Known","c_status":"Known"}
        self.assertAlmostEqual(acquisition_score(.65,a,b,15,100,1,1,1,"fixed")[0],1.)
        self.assertAlmostEqual(acquisition_score(.65,a,b,15,100,1,1,1,"adaptive")[0],.86)
    def test_fallback(self):
        for status in ("NA","Unknown"):
            a={"x":.8,"c":None,"x_status":"Known","c_status":status}
            b={"x":.5,"c":.4,"x_status":"Known","c_status":"Known"}
            for mode in ("fixed","adaptive"):
                self.assertEqual(acquisition_score(.5,a,b,10,100,1,1,1,mode),(.4,"fallback"))
    def test_ablation(self):
        a={"x":.8,"c":None,"x_status":"Known","c_status":"Unknown"};b=dict(a,x=.5)
        self.assertAlmostEqual(acquisition_score(.5,a,b,0,100,1,0,0,"fixed")[0],.8)
    def test_initial_fallback(self):self.assertEqual(self.case()["trace"][0]["score_mode"],"fallback")
    def test_hard_guards(self):
        for mode in ("rank","fixed","adaptive"):
            r=self.case(mode=mode);self.assertNotIn("bad",r["paths"])
            self.assertEqual(self.case(mode=mode,required=["bad"])["status"],"Blocked")
            self.assertEqual(self.case(mode=mode,versions={})["paths"],[])
    def test_budget(self):
        for mode in ("rank","fixed","adaptive"):
            r=self.case(mode=mode,max_tokens=60)
            self.assertLessEqual(r["tokens"],60)
            self.assertTrue(all(t["tokens"]<=60 for t in r["trace"]))
        self.assertIsNone(self.case(max_tokens=1)["tokens"])
    def test_common_stop(self):
        for mode in ("rank","fixed","adaptive"):
            self.assertEqual(self.case(mode=mode,seed=["a","b"],stop_threshold=0)["reason"],"common_stop")
    def test_cycle(self):
        r=self.case(cycle=Cycle("fixture",2,0,"v1"),windows={p:[1] for p in self.docs},horizon=2)
        self.assertEqual(r["trace"][0]["action"],"wait")
        self.assertEqual(r["trace"][1]["phase_status"],"Known")
    def test_deterministic(self):
        self.assertEqual(self.case(),self.case(docs=dict(reversed(list(self.docs.items())))))
    def test_invalid(self):
        with self.assertRaises(ValueError):self.case(beta=float("nan"))
        with self.assertRaises(ValueError):self.case(windows={})
    def test_rank_equivalence(self):
        a=self.case(mode="rank");b=self.case(mode="adaptive",beta=0,gamma=0)
        self.assertEqual(a["paths"],b["paths"])
        self.assertEqual([t["score"] for t in a["trace"]],[t["score"] for t in b["trace"]])
