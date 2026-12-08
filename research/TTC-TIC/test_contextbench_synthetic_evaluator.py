import unittest,json
from contextbench_synthetic_evaluator import evaluate,digest
def pack(paths,mid="synthetic-01"):
    return json.dumps(dict(mission_id=mid,paths=paths)).encode()
class Evaluator(unittest.TestCase):
    def score(self,a,b):return evaluate(a,digest(a),b)
    def test_exact(self):self.assertEqual(self.score(pack(["a.py"]),pack(["a.py"]))["f1"],1)
    def test_partial(self):self.assertEqual(self.score(pack(["a.py","c.py"]),pack(["a.py","b.py"]))["f1"],.5)
    def test_empty(self):self.assertEqual(self.score(pack([]),pack(["a.py"]))["f1"],0)
    def test_tamper(self):
        a=pack(["a.py"])
        with self.assertRaises(ValueError):evaluate(a+b" ",digest(a),a)
    def test_mission(self):
        with self.assertRaises(ValueError):self.score(pack(["a.py"]),pack(["a.py"],"synthetic-02"))
    def test_duplicate(self):
        with self.assertRaises(ValueError):self.score(pack(["a.py","a.py"]),pack(["a.py"]))
    def test_traversal(self):
        with self.assertRaises(ValueError):self.score(pack(["../gold"]),pack(["a.py"]))
    def test_reference_hidden(self):
        r=self.score(pack(["a.py"]),pack(["private-secret.py"]))
        self.assertNotIn("private-secret",json.dumps(r))
    def test_empty_gold(self):
        with self.assertRaises(ValueError):self.score(pack([]),pack([]))
    def test_real_mission_denied(self):
        with self.assertRaises(ValueError):self.score(pack(["a.py"],"real-01"),pack(["a.py"],"real-01"))
