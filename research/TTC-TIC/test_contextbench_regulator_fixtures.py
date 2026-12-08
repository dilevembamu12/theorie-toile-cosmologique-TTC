import unittest
from contextbench_regulator_fixtures import generate,audit,FAMILIES,SPLITS
from contextbench_hybrid_regulator import regulate
from contextbench_ablation import ByteTokenizer
from contextbench_phase import Cycle
class Fixtures(unittest.TestCase):
    def test_audit(self):
        r=audit();self.assertEqual(r["counts"],{"development":72,"calibration":216,"evaluation":432})
        self.assertEqual(r["total"],720);self.assertEqual(r["unique_observable_fingerprints"],720)
    def test_invalid(self):
        with self.assertRaises(ValueError):generate("evaluation","lexical",48)
        with self.assertRaises(ValueError):generate("unknown","lexical",0)
    def test_family_properties(self):
        p,g=generate("development","complementarity",0)
        self.assertGreaterEqual(len(g["gold"]),2)
        self.assertTrue(p["required"])
        p,g=generate("development","missing",0)
        self.assertEqual(len(p["docs"])-len(p["deps"]),3)
        self.assertEqual(len(p["docs"])-len(p["versions"]),2)
        p,g=generate("development","versions",0)
        self.assertEqual(list(p["versions"].values()).count("v2"),2)
    def test_development_integration(self):
        for family in FAMILIES:
            for i in range(8):
                p,g=generate("development",family,i)
                args={k:p[k] for k in ("query","docs","deps","version","versions","required","max_files","horizon","windows")}
                args["cycle"]=Cycle(**p["cycle"]) if p["cycle"] else None
                r=regulate(**args,rankings=[sorted(p["docs"])],tokenizer=ByteTokenizer(),max_tokens=p["max_bytes"])
                if r["status"]=="Stopped":
                    self.assertLessEqual(r["tokens"],p["max_bytes"])
                    self.assertTrue(set(p["required"])<=set(r["paths"]))
                    self.assertTrue(all(p["versions"].get(x)=="v1" for x in r["paths"]))
                else:self.assertEqual(r["paths"],[])
