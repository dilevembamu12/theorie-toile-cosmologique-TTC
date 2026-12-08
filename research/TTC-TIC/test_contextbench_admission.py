import hashlib,json,unittest
from unittest.mock import patch
import contextbench_admission as a
class Admission(unittest.TestCase):
    def setUp(self):
        self.meta=dict(instance_id="x",original_inst_id="y",repo="a/b",language="Python",base_commit="a"*40,source="fixture")
        self.raw=json.dumps({"rows":[{"instance_id":"x","repo":"a/b","partition":"pilot"}]}).encode()
        self.inv=json.dumps([self.meta]).encode()
        for key,raw in (("DIGEST",self.raw),("SOURCE",self.inv)):
            p=patch.object(a,key,hashlib.sha256(raw).hexdigest());p.start();self.addCleanup(p.stop)
    def call(self,m=None,p="pilot",r=None,i=None):
        return a.admit(self.meta if m is None else m,self.raw if r is None else r,self.inv if i is None else i,p)
    def test_allowed(self):self.assertEqual(self.call(),self.meta)
    def test_confirmatory(self):
        with self.assertRaises(PermissionError):self.call(p="confirmatory")
    def test_wrong_partition(self):
        with self.assertRaises(PermissionError):self.call(p="development")
    def test_gold_field(self):
        with self.assertRaises(ValueError):self.call(m=dict(self.meta,gold="secret"))
    def test_tampered_manifest(self):
        with self.assertRaises(ValueError):self.call(r=self.raw+b" ")
    def test_tampered_inventory(self):
        with self.assertRaises(ValueError):self.call(i=self.inv+b" ")
    def test_wrong_repo(self):
        with self.assertRaises(PermissionError):self.call(m=dict(self.meta,repo="c/d"))
    def test_wrong_commit(self):
        with self.assertRaises(PermissionError):self.call(m=dict(self.meta,base_commit="b"*40))
