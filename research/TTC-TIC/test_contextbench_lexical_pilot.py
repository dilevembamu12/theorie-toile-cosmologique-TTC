import unittest
from contextbench_lexical_pilot import tokens,compare,shingles,cases,calibrate
class LexicalTests(unittest.TestCase):
    def test_identical(self):
        s=tokens(cases()[0][2]);self.assertEqual(compare(s,s,10)["jaccard"],1)
    def test_comments(self):
        _,_,a,b=cases()[1];self.assertEqual(tokens(a),tokens(b))
    def test_rename(self):
        _,_,a,b=cases()[2];self.assertEqual(tokens(a,True),tokens(b,True))
    def test_short(self):
        self.assertEqual(compare(["x"],["x"],5)["status"],"too_short")
    def test_shingles(self):
        self.assertEqual(shingles(["a","b","c"],2),{("a","b"),("b","c")})
    def test_unrelated(self):
        _,_,a,b=cases()[4];self.assertLess(compare(tokens(a),tokens(b),10)["jaccard"],.7)
    def test_calibration(self):
        r=calibrate();self.assertEqual(len(r["cases"]),36);self.assertEqual(len(r["metrics"]),18)
if __name__=="__main__": unittest.main()
