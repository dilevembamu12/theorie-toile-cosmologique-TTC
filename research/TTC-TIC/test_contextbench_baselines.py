import unittest
from contextbench_baselines import rank,tokens
class Baselines(unittest.TestCase):
    def setUp(self):self.docs={"a.py":"invoice total tax","b.py":"garden flowers","c.py":"network socket"}
    def test_lexical(self):
        for m in ("tfidf","bm25","rrf"):self.assertEqual(rank("invoice tax",self.docs,m,1),["a.py"])
    def test_deterministic(self):
        for m in ("random","tfidf","bm25","rrf"):self.assertEqual(rank("tax",self.docs,m,3),rank("tax",dict(reversed(list(self.docs.items()))),m,3))
    def test_budget(self):
        for m in ("random","tfidf","bm25","rrf"):
            self.assertEqual(len(rank("tax",self.docs,m,2)),2)
            self.assertEqual(len(set(rank("tax",self.docs,m,10))),3)
    def test_empty(self):
        self.assertEqual(rank("",{},"bm25",5),[])
        self.assertEqual(rank("",self.docs,"tfidf",0),[])
    def test_invalid(self):
        with self.assertRaises(ValueError):rank("",self.docs,"bad",1)
        with self.assertRaises(ValueError):rank("",self.docs,"bm25",-1)
    def test_tokenize(self):self.assertEqual(tokens("invoiceTotal_tax"),["invoice","total","tax"])
    def test_zero_match(self):self.assertEqual(rank("unseen",self.docs,"bm25",3),sorted(self.docs))
