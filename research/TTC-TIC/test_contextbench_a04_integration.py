"""A04.06 integrated synthetic workflow, never reads ContextBench gold."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import contextbench_admission as admission
from contextbench_submission_registry import connect,create,submit,seal,release
def payload(mid,paths):
    return json.dumps({"mission_id":mid,"paths":paths},sort_keys=True).encode()
class Integration(unittest.TestCase):
    def test_full_synthetic_cycle(self):
        ids=["synthetic-"+str(i) for i in range(5)]
        inventory=[dict(instance_id=m,original_inst_id=m,repo="fixture/repo",language="Python",base_commit="a"*40,source="fixture") for m in ids]
        inv=json.dumps(inventory).encode()
        manifest=json.dumps({"rows":[dict(instance_id=m,repo="fixture/repo",partition="pilot") for m in ids]}).encode()
        with tempfile.TemporaryDirectory() as temp, patch.object(admission,"DIGEST",hashlib.sha256(manifest).hexdigest()),patch.object(admission,"SOURCE",hashlib.sha256(inv).hexdigest()):
            db=connect(Path(temp)/"registry.sqlite")
            try:
                accepted=[admission.admit(r,manifest,inv,"pilot")["instance_id"] for r in inventory]
                create(db,"fixture",["baseline","ttc"],accepted)
                refs={m:payload(m,["a.py","b.py"]) for m in ids}
                for m in accepted:
                    for arm,paths in (("baseline",["a.py","c.py"]),("ttc",["a.py","b.py"])):
                        raw=payload(m,paths)
                        receipt=submit(db,"fixture",arm,raw)
                        self.assertEqual(receipt,{"status":"accepted","sha256":hashlib.sha256(raw).hexdigest()})
                with self.assertRaises(PermissionError):release(db,"fixture",refs)
                seal(db,"fixture")
                result=release(db,"fixture",refs)
                self.assertEqual(result["arms"]["baseline"]["f1"],.5)
                self.assertEqual(result["arms"]["ttc"]["f1"],1)
                self.assertNotIn("a.py",json.dumps(result))
                with self.assertRaises(PermissionError):release(db,"fixture",refs)
            finally:db.close()
    def test_confirmatory_gate(self):
        with self.assertRaises(PermissionError):admission.admit({},b"",b"","confirmatory")
