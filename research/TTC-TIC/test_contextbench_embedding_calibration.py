import unittest
from contextbench_embedding_calibration import pack
class TokenBudget(unittest.TestCase):
    class FixtureTokenizer:
        def encode(self,text,**kw):return list(text.encode())
    def test_budget(self):
        r=pack(["large","small"],{"large":"x"*1000,"small":"é"},self.FixtureTokenizer(),1,100)
        self.assertEqual(r["paths"],["small"]);self.assertLessEqual(r["tokens"],100)
    def test_empty(self):self.assertEqual(pack([],{},self.FixtureTokenizer(),0,2)["tokens"],2)
    def test_too_small(self):
        with self.assertRaises(ValueError):pack([],{},self.FixtureTokenizer(),0,1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):pack(["a","a"],{"a":"x"},self.FixtureTokenizer(),2,100)
