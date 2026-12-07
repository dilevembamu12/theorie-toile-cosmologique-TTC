import unittest
from contextbench_inventory import validate, reconcile

def row(i, repo="org/repo"):
    return dict(instance_id=str(i), original_inst_id=str(i), repo=repo,
                language="rust", base_commit="a"*40, source="fixture")

class InventoryTests(unittest.TestCase):
    def test_sort(self):
        self.assertEqual(validate([row(2),row(1)],2),[row(1),row(2)])
    def test_duplicate(self):
        with self.assertRaises(ValueError): validate([row(1),row(1)],2)
    def test_count(self):
        with self.assertRaises(ValueError): validate([row(1)],2)
    def test_gold_rejected(self):
        with self.assertRaises(ValueError): validate([dict(row(1),gold_context="secret")],1)
    def test_commit(self):
        with self.assertRaises(ValueError): validate([dict(row(1),base_commit="main")],1)
    def test_overlap(self):
        x=reconcile([row(1),row(2)],[row(1),row(3)])
        self.assertEqual((x["shared_ids"],x["verified_only"],x["main_repos"]),(1,1,1))
    def test_conflict(self):
        self.assertEqual(reconcile([row(1)],[row(1,"other/repo")])["shared_metadata_conflicts"],["1"])

if __name__=="__main__":
    unittest.main()
