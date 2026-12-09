import unittest
from contextbench_mission_provenance import *
class Provenance(unittest.TestCase):
    def setUp(self):
        self.m={"instance_id":"synthetic-01","original_inst_id":"fixture-01","repo":"example/project","language":"Python","base_commit":"a"*40,"source":"synthetic-fixture"}
        self.task=b"Implement the invoice total."
        self.k=b"K"*32
        self.man=build_synthetic(self.m,self.task,"b"*64,"campaign","reviewer","review-01","c"*64)
    def sign(self,m):return mac(self.k,{"action":"mission-admit","manifest":m})
    def admit(self,m=None,task=None,campaign="campaign",source="c"*64,snapshot="b"*64,sig=None):
        m=self.man if m is None else m
        return admit_synthetic(m,self.sign(m) if sig is None else sig,self.k,self.task if task is None else task,campaign,source,snapshot)
    def test_valid(self):
        r=self.admit();self.assertEqual(r["task"],self.task.decode());self.assertEqual(r["base_commit"],"a"*40)
        self.assertFalse(set(r)&PRIVATE_FIELDS)
    def test_task_tamper(self):
        with self.assertRaises(ValueError):self.admit(task=b"Different task")
    def test_wrong_signature(self):
        with self.assertRaises(ValueError):self.admit(sig="0"*64)
    def test_campaign(self):
        with self.assertRaises(ValueError):self.admit(campaign="other")
    def test_source(self):
        with self.assertRaises(ValueError):self.admit(source="d"*64)
    def test_snapshot(self):
        with self.assertRaises(ValueError):self.admit(snapshot="d"*64)
    def test_private_fields(self):
        for f in PRIVATE_FIELDS:
            with self.assertRaises(ValueError):validate_metadata(dict(self.m,**{f:"private"}))
    def test_extra_manifest(self):
        with self.assertRaises(ValueError):self.admit(dict(self.man,gold_context="private"))
    def test_real(self):
        with self.assertRaises(PermissionError):admit_real(self.man)
        with self.assertRaises(ValueError):build_synthetic(dict(self.m,instance_id="real-01"),self.task,"b"*64,"campaign","reviewer","review-01","c"*64)
    def test_invalid_metadata(self):
        for change in ({"repo":"../project"},{"base_commit":"main"},{"source":"ContextBench"},{"language":"Python\n"}):
            with self.assertRaises(ValueError):build_synthetic(dict(self.m,**change),self.task,"b"*64,"campaign","reviewer","review-01","c"*64)
    def test_invalid_task(self):
        for t in (b"",b"\xff",b"\x00",b"x"*65537):
            with self.assertRaises(ValueError):self.admit(task=t)
    def test_scope(self):
        with self.assertRaises(ValueError):self.admit(dict(self.man,scope="real"))
