import unittest
from contextbench_coherence import classify,solutions,profile
class Coherence(unittest.TestCase):
    def test_observation(self):
        for b,s,e in [([],[], "Infeasible"),([1],[1],"ROBUST"),([1],[2],"INCOMPATIBLE"),([1,2],[1],"MIXED")]:
            self.assertEqual(classify(b,s),e)
    def test_pairwise_not_global(self):
        d={x:[0,1] for x in "xyz"};eq={(0,0),(1,1)};neq={(0,1),(1,0)}
        r=[("x","y",eq),("y","z",eq),("z","x",neq)]
        self.assertFalse(solutions(d,r))
        for i in range(3):self.assertTrue(solutions(d,r[:i]+r[i+1:]))
    def test_empty_registry(self):self.assertEqual(len(solutions({"x":[0,1]},[])),2)
    def test_bound(self):
        with self.assertRaises(ValueError):solutions({"x":range(10),"y":range(10)},[],99)
    def test_dependencies(self):
        d={"a":"","b":""};deps={"a":["b"],"b":[]};v={"a":"v1","b":"v1"}
        self.assertEqual(profile(d,["a"],deps,"v1",v)["structural"]["value"],0)
        self.assertEqual(profile(d,["a","b"],deps,"v1",v)["structural"]["value"],1)
    def test_version_mismatch(self):
        r=profile({"a":"","b":""},["a","b"],{"a":["b"],"b":[]},"v1",{"a":"v1","b":"v2"})
        self.assertEqual(r["structural"]["value"],1);self.assertEqual(r["version"]["status"],"FAIL")
    def test_unknown(self):
        r=profile({"a":""},["a"],{},"v1",{})
        self.assertIsNone(r["structural"]["value"]);self.assertEqual(r["version"]["status"],"Unknown");self.assertIsNone(r["epistemic"]["value"])
    def test_na(self):self.assertEqual(profile({"a":""},["a"],{"a":[]},"v1",{"a":"v1"})["structural"]["status"],"NA")
    def test_invalid(self):
        with self.assertRaises(ValueError):profile({"a":""},["a"],{"a":["b"]},"v1",{})
        with self.assertRaises(ValueError):solutions({"x":[0],"y":[0]},[("x","y",{(1,0)})])
