import unittest,sqlite3
from contextbench_context_isolation import *
class Isolation(unittest.TestCase):
    def setUp(self):
        self.s=dict(tenant="tenant-a",project="project-a",campaign="campaign-a",mission="synthetic-01",partition="development",commit="a"*40,contract="b"*64,snapshot="c"*64)
        self.k=b"K"*32;self.store=ContextStore(self.k);self.blobs={"src/a.py":b"example"}
        self.m=manifest(self.s,self.blobs);self.sig=mac(self.k,{"action":"mount","manifest":self.m})
        self.store.mount(self.s,self.m,self.sig,self.blobs)
        self.db=connect(":memory:");self.f=fingerprint("a"*64,"b"*64)
    def test_get(self):self.assertEqual(self.store.get(self.s,self.s,"src/a.py"),b"example")
    def test_scope_dimensions(self):
        for k,v in dict(tenant="tenant-b",project="project-b",campaign="campaign-b",mission="synthetic-02",partition="evaluation",commit="d"*40,contract="d"*64,snapshot="d"*64).items():
            with self.subTest(k=k):
                other=dict(self.s,**{k:v})
                self.assertNotEqual(namespace(other),namespace(self.s))
                with self.assertRaises(ValueError):self.store.get(self.s,other,"src/a.py")
    def test_path(self):
        for p in ("../secret","secret.py","/src/a.py"):
            with self.assertRaises(ValueError):self.store.get(self.s,self.s,p)
    def test_bad_signature(self):
        with self.assertRaises(ValueError):self.store.mount(self.s,self.m,"0"*64,self.blobs)
    def test_wrong_bytes(self):
        with self.assertRaises(ValueError):self.store.mount(self.s,self.m,self.sig,{"src/a.py":b"altered"})
    def test_scope_mount(self):
        with self.assertRaises(ValueError):self.store.mount(dict(self.s,project="project-b"),self.m,self.sig,self.blobs)
    def test_duplicate_mount(self):
        with self.assertRaises(ValueError):self.store.mount(self.s,self.m,self.sig,self.blobs)
    def test_tamper(self):
        self.store.data[namespace(self.s)][1]["src/a.py"]=b"bad"
        with self.assertRaises(ValueError):self.store.get(self.s,self.s,"src/a.py")
    def test_real_denied(self):
        with self.assertRaises(ValueError):scope(dict(self.s,mission="real-01"))
    def test_cross_partition(self):
        allocate(self.db,"a","development",[self.f])
        with self.assertRaises(ValueError):allocate(self.db,"b","evaluation",[self.f])
        self.assertIsNone(self.db.execute("SELECT 1 FROM holdout WHERE campaign='b'").fetchone())
    def test_cross_campaign(self):
        allocate(self.db,"a","evaluation",[self.f]);release_once(self.db,"a")
        with self.assertRaises(ValueError):allocate(self.db,"b","evaluation",[self.f])
    def test_release_once(self):
        allocate(self.db,"a","evaluation",[self.f]);release_once(self.db,"a")
        with self.assertRaises(ValueError):release_once(self.db,"a")
    def test_unallocated_release(self):
        with self.assertRaises(ValueError):release_once(self.db,"a")
    def test_repeat_development(self):
        allocate(self.db,"a","development",[self.f]);allocate(self.db,"a","development",[self.f])
    def test_holdout_roster_fixed(self):
        allocate(self.db,"a","evaluation",[self.f])
        with self.assertRaises(ValueError):allocate(self.db,"a","evaluation",["c"*64])
    def test_immutable(self):
        allocate(self.db,"a","development",[self.f])
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute("DELETE FROM allocation")
