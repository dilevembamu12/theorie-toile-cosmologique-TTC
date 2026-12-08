import unittest
from contextbench_shared_evidence import source_entries,select_targets,blob_size
class EvidenceTests(unittest.TestCase):
    def test_paths(self):
        raw=b"100644 blob abc\tSrc/A.py\0"+b"100644 blob def\tvendor/B.py\0"+b"120000 blob ghi\tlink.py\0"
        self.assertEqual(list(source_entries(raw,{"py"},{"vendor"})),[("abc","Src/A.py")])
    def test_pairs(self):
        targets,pairs=select_targets({"mui/material":{"a","b"},"mui/material-ui":{"a","c"},"other/repo":{"b","c"}})
        self.assertEqual(len(pairs),3)
        self.assertEqual(sum(p["deferred"] for p in pairs),1)
        self.assertEqual(targets["other/repo"],{"b","c"})
        self.assertEqual(targets["mui/material"],{"b"})
    def test_no_overlap(self):
        self.assertEqual(select_targets({"a":{"1"},"b":{"2"}})[1],[])
    def test_size(self):
        self.assertEqual(blob_size(None,"remote","oid",lambda *args:b"42\n"),(42,None))
if __name__=="__main__": unittest.main()
