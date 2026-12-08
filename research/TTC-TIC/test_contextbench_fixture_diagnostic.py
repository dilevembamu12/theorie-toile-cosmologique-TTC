import unittest
from contextbench_fixture_diagnostic import inspect,marker_paths
class Diagnostic(unittest.TestCase):
    def test_scope(self):
        r=inspect()
        self.assertEqual(r["scenarios"],72)
        self.assertTrue(all(x["id"].startswith("development-") for x in r["rows"]))
        self.assertEqual(len(r["groups"]),9)
    def test_marker(self):
        self.assertEqual(marker_paths({"a":"text\nreturn result\ndetail","b":"text\nexample only"}),{"a"})
    def test_distractor_construction(self):
        r=inspect()["groups"]["distractors"]
        self.assertEqual(r["all_other_strictly_above_gold"],8)
        self.assertEqual(r["marker_exact"],8)
