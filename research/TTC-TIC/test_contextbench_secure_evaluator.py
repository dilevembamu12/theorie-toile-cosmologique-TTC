import unittest,sqlite3
from contextbench_secure_evaluator import *
class Secure(unittest.TestCase):
    def setUp(self):
        self.db=connect(":memory:");self.op=b"O"*32;self.a=b"A"*32;self.b=b"B"*32
        self.e=Evaluator(self.db,self.op,{"a":self.a,"b":self.b})
        self.ms=["synthetic-"+str(i) for i in range(5)]
        self.refs={m:canonical({"mission_id":m,"paths":["gold.py"]}) for m in self.ms}
        self.man=manifest_for("c",["a","b"],self.ms,{m:["gold.py","other.py"] for m in self.ms},self.refs)
        self.e.create(self.man,mac(self.op,{"action":"create","manifest":self.man}))
    def submit(self,m=None,a="a",key=None,paths=None,c="c"):
        m=m or self.ms[0];raw=canonical({"mission_id":m,"paths":paths if paths is not None else ["gold.py"]})
        sig=mac(key or self.a,{"action":"submit","campaign":c,"arm":a,"mission":m,"sha256":sha(raw)})
        return self.e.submit(c,a,raw,sig)
    def seal(self):self.e.seal("c",mac(self.op,{"action":"seal","campaign":"c"}))
    def release(self,refs=None):return self.e.release("c",refs if refs is not None else self.refs,mac(self.op,{"action":"release","campaign":"c"}))
    def fill(self):
        for m in self.ms:self.submit(m);self.submit(m,a="b",key=self.b,paths=[])
    def test_lifecycle(self):
        self.fill();self.seal();r=self.release();self.assertEqual(r["arms"]["a"]["f1"],1);self.assertEqual(r["arms"]["b"]["f1"],0)
        self.assertNotIn("gold.py",str(r))
        with self.assertRaises(ValueError):self.release()
    def test_impersonation(self):
        with self.assertRaises(ValueError):self.submit(a="b")
    def test_wrong_role(self):
        with self.assertRaises(ValueError):self.e.seal("c",mac(self.a,{"action":"seal","campaign":"c"}))
    def test_duplicate(self):
        self.submit()
        with self.assertRaises(ValueError):self.submit()
    def test_unknown_path(self):
        with self.assertRaises(ValueError):self.submit(paths=["secret.py"])
    def test_early_release(self):
        with self.assertRaises(ValueError):self.release()
    def test_incomplete_seal(self):
        with self.assertRaises(ValueError):self.seal()
    def test_reference_substitution(self):
        self.fill();self.seal();r=dict(self.refs);r[self.ms[0]]=canonical({"mission_id":self.ms[0],"paths":["other.py"]})
        with self.assertRaises(ValueError):self.release(r)
        self.assertEqual(self.release()["arms"]["a"]["f1"],1)
    def test_receipt_immutable(self):
        self.submit()
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute("UPDATE receipt SET digest='bad'")
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute("DELETE FROM receipt")
    def test_after_seal(self):
        self.fill();self.seal()
        with self.assertRaises(ValueError):self.submit()
    def test_strict(self):
        for p in ["../gold","C:foo","a\u200b.py","a\u007f.py","e\u0301.py"]:
            with self.assertRaises(ValueError):strict(canonical({"mission_id":self.ms[0],"paths":[p]}))
    def test_oversize(self):
        with self.assertRaises(ValueError):strict(b" "*524289)
    def test_real_denied(self):
        with self.assertRaises(ValueError):strict(canonical({"mission_id":"real-01","paths":[]}))
    def test_role_key_reuse(self):
        with self.assertRaises(ValueError):Evaluator(self.db,self.op,{"a":self.op})
    def test_seal_tamper(self):
        self.fill();self.seal();self.db.execute("UPDATE campaign SET seal='bad'");self.db.commit()
        with self.assertRaises(ValueError):self.release()
