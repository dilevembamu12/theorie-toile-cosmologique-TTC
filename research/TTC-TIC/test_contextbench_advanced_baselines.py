import unittest
from contextbench_advanced_baselines import dense,import_graph,graph_rank,fuse,budget,compare
class Advanced(unittest.TestCase):
    def setUp(self):
        self.docs={"pkg/main.py":"from . import tax\ninvoice total","pkg/tax.py":"rate = 1","garden.py":"flowers"}
        self.vec={"pkg/main.py":[1.,0.],"pkg/tax.py":[.9,.1],"garden.py":[0.,1.]}
    def test_dense(self):self.assertEqual(dense([1.,0.],self.vec,self.docs)[0],"pkg/main.py")
    def test_dimension(self):
        with self.assertRaises(ValueError):dense([1.],self.vec,self.docs)
    def test_nonfinite(self):
        with self.assertRaises(ValueError):dense([float("nan"),0.],self.vec,self.docs)
    def test_missing(self):
        with self.assertRaises(ValueError):dense([1.,0.],{},self.docs)
    def test_graph(self):
        edges,errors=import_graph(self.docs)
        # Fixture main contains invalid bare text; replace with valid Python.
        d=dict(self.docs);d["pkg/main.py"]="from . import tax\n# invoice total"
        edges,errors=import_graph(d)
        self.assertEqual(edges["pkg/main.py"],{"pkg/tax.py"});self.assertFalse(errors)
        self.assertEqual(set(graph_rank("invoice",d,edges)),set(d))
    def test_parse_errors(self):self.assertIn("pkg/main.py",import_graph(self.docs)[1])
    def test_fusion(self):self.assertEqual(fuse([["a","b"],["a","b"]],{"a":"","b":""}),["a","b"])
    def test_budget(self):
        r=budget(["large","tiny"],{"large":"x"*1000,"tiny":"é"},1,100)
        self.assertEqual(r["paths"],["tiny"]);self.assertLessEqual(r["bytes"],100)
    def test_zero(self):self.assertEqual(budget(["a"],{"a":"x"},0,100)["paths"],[])
    def test_compare(self):
        a=compare("invoice",self.docs,[1.,0.],self.vec,2,100)
        self.assertEqual(len(a["methods"]),7)
        for v in a["methods"].values():self.assertLessEqual(v["bytes"],100);self.assertLessEqual(len(v["paths"]),2)
        b=compare("invoice",dict(reversed(list(self.docs.items()))),[1.,0.],self.vec,2,100)
        self.assertEqual(a,b)
