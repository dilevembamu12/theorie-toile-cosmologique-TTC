import unittest
from contextbench_resource_probe import quantiles,timed,params_for,retrieve
from contextbench_regulator_evaluation import load_freeze
from contextbench_regulator_fixtures import generate
class Resources(unittest.TestCase):
    def test_quantiles(self):
        self.assertEqual(quantiles(range(1,101))["p95"],95)
        self.assertEqual(quantiles([1,3])["median"],2)
    def test_clock(self):
        v,t=timed(lambda:42);self.assertEqual(v,42);self.assertGreaterEqual(t["wall_ns"],0);self.assertGreaterEqual(t["cpu_ns"],0)
    def test_parameters(self):
        f,_=load_freeze()
        self.assertEqual(params_for("adaptive","fill",f),("adaptive",(0,0,.25)))
        self.assertEqual(params_for("cost_control","lexical_stop",f),("rank",(0,0,1)))
    def test_no_encoder_lexical(self):
        p,_=generate("development","lexical",0)
        for m in ("bm25","tfidf","graph"):
            self.assertEqual(set(retrieve(p,m,None,None)[0]),set(p["docs"]))
