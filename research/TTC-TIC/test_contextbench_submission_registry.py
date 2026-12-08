import json,sqlite3,tempfile,unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextbench_submission_registry import connect,create,submit,seal,release
def pack(m,p="a.py"):
    return json.dumps({"mission_id":m,"paths":[p]}).encode()
class Registry(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"reg.sqlite";self.db=connect(self.path);self.addCleanup(self.db.close)
        self.ms=["synthetic-"+str(i) for i in range(5)]
        create(self.db,"trial",["baseline","ttc"],self.ms)
        self.refs={m:pack(m) for m in self.ms}
    def fill(self):
        for a in ("baseline","ttc"):
            for m in self.ms:submit(self.db,"trial",a,pack(m))
    def test_receipt_no_score(self):
        self.assertEqual(set(submit(self.db,"trial","ttc",pack(self.ms[0]))),{"status","sha256"})
    def test_replay(self):
        submit(self.db,"trial","ttc",pack(self.ms[0]))
        with self.assertRaises(PermissionError):submit(self.db,"trial","ttc",pack(self.ms[0],"b.py"))
    def test_unknown_arm(self):
        with self.assertRaises(PermissionError):submit(self.db,"trial","other",pack(self.ms[0]))
    def test_unknown_mission(self):
        with self.assertRaises(PermissionError):submit(self.db,"trial","ttc",pack("synthetic-unknown"))
    def test_early_release(self):
        with self.assertRaises(PermissionError):release(self.db,"trial",self.refs)
    def test_incomplete_seal(self):
        with self.assertRaises(PermissionError):seal(self.db,"trial")
    def test_after_seal(self):
        self.fill();seal(self.db,"trial")
        with self.assertRaises(PermissionError):submit(self.db,"trial","ttc",pack(self.ms[0]))
    def test_aggregate_once(self):
        self.fill();seal(self.db,"trial");r=release(self.db,"trial",self.refs)
        self.assertEqual(r["arms"]["ttc"]["f1"],1)
        self.assertNotIn("synthetic-0",json.dumps(r));self.assertNotIn("a.py",json.dumps(r))
        with self.assertRaises(PermissionError):release(self.db,"trial",self.refs)
    def test_tamper(self):
        self.fill();seal(self.db,"trial")
        with self.db:self.db.execute("UPDATE receipt SET response=? WHERE mission=?",(pack(self.ms[0],"b.py"),self.ms[0]))
        with self.assertRaises(ValueError):release(self.db,"trial",self.refs)
    def test_wrong_reference(self):
        self.fill();seal(self.db,"trial");refs=dict(self.refs);refs[self.ms[0]]=pack(self.ms[1])
        with self.assertRaises(ValueError):release(self.db,"trial",refs)
    def test_small_cohort(self):
        with self.assertRaises(ValueError):create(self.db,"tiny",["ttc"],self.ms[:4])
    def test_concurrent_replay(self):
        def attempt(_):
            db=connect(self.path)
            try:
                submit(db,"trial","ttc",pack(self.ms[0]));return True
            except PermissionError:return False
            finally:db.close()
        with ThreadPoolExecutor(max_workers=2) as pool:self.assertEqual(sum(pool.map(attempt,range(2))),1)
