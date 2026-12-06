import unittest
import collect_literature_calibration as c
class TestCalibration(unittest.TestCase):
 def test_doi(self):
  self.assertEqual(c.norm_doi("https://doi.org/10.123/A"),"10.123/a")
 def test_arxiv(self):
  self.assertEqual(c.arxiv_id("https://arxiv.org/abs/2202.04579v3"),"2202.04579")
  self.assertEqual(c.arxiv_id("10.48550/arxiv.2202.04579"),"2202.04579")
 def test_union_and_title(self):
  rows=[dict(title="Paper A",doi="10.48550/arxiv.2202.04579",id="x",family="Q2"),dict(title="Paper A",doi=None,id="https://arxiv.org/abs/2202.04579v2",family="Q2"),dict(title="Paper A",doi="10.1234/other",id="y",family="Q2")]
  g,t,f=c.summarize(rows,[])
  self.assertEqual(len(g),2)
  self.assertEqual(len(t),1)
  self.assertIn("2202.04579",f["Q2"]["found"])
 def test_query(self):
  self.assertIn("offset=20",c.url_for("crossref","cellular sheaves",1))
  self.assertIn("page=2",c.url_for("openalex","cellular sheaves",1))
  self.assertIn("start=20",c.url_for("arxiv","cellular sheaves",1))
 def test_title(self):
  self.assertEqual(c.titlekey("  Paper-A!"),"paper a")
if __name__=="__main__": unittest.main()
