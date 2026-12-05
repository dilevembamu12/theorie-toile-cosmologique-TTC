"""R13 consolidation gates for the R01-R22 consolidation snapshot.

Checks prove repository consistency and reproducibility, not physical validity.
Run in the research checkout with the locked R07 dependencies.
"""
import ast
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import unittest
import numpy as np

BASE = Path(__file__).resolve().parent.parent
HERE = BASE / "TTC-R13"
STAGES = ("01","02","03","04","05","06","08","09","10","11","12","13","14","15","16","17","18","19","20","21","22")
COUNTS = dict(zip(STAGES, (8,11,16,14,16,15,14,12,14,12,14,14,15,18,13,16,16,16,18,45,81)))
DELIVERIES = {
    "14": ("ttc_gravity.py","test_gravity.py","TTC-R14-GRAVITATION.md"),
    "15": ("ttc_newton.py","test_newton.py","TTC-R15-LIMITE-NEWTONIENNE.md"),
    "16": ("ttc_lensing.py","test_lensing.py","TTC-R16-LENTILLAGE.md"),
    "17": ("ttc_selfgrav.py","test_selfgrav.py","TTC-R17-AUTOGRAVITATION.md"),
    "18": ("ttc_cosmology.py","test_cosmology.py","TTC-R18-COSMOLOGIE.md"),
    "19": ("ttc_growth.py","test_growth.py","TTC-R19-PERTURBATIONS.md"),
    "20": ("ttc_calibration.py","test_calibration.py","TTC-R20-OBSERVATIONS.md","PROTOCOL.md","cc-pilot.csv","sparc-pilot.csv"),
    "21": ("ttc_interactions.py","test_interactions.py","ttc_gpp.py","test_gpp.py","run_gpp.py","gpp-benchmark.json","gpp-test-results.txt","ttc_tf.py","test_tf.py","tf-benchmark.json","tf-test-results.txt","ttc_interacting_growth.py","test_interacting_growth.py","interacting-growth-benchmark.json","interacting-growth-tests.txt","ttc_viability.py","test_viability.py","viability-benchmark.json","viability-test-results.txt","combined-test-results.txt","TTC-R21-INTERACTIONS.md"),
}

def rows(name, prefix):
    return [line.split("|")[1:-1] for line in (HERE / name).read_text(encoding="utf-8").splitlines()
            if re.match(r"^\| "+prefix+r"\d+ ", line)]

def methods(stage):
    found=[]
    for p in (BASE / ("TTC-R"+stage)).glob("test_*.py"):
        tree=ast.parse(p.read_text(encoding="utf-8"))
        for cls in tree.body:
            if isinstance(cls,ast.ClassDef):
                found.extend(n.name for n in cls.body if isinstance(n,ast.FunctionDef) and n.name.startswith("test_"))
    return found

def manifest(name):
    return [tuple(line.split()) for line in (HERE/name).read_text(encoding="utf-8").splitlines() if line.strip()]

def git_blob(path):
    data=path.read_bytes()
    return hashlib.sha1(("blob "+str(len(data))+"\0").encode("ascii")+data).hexdigest()

def load(stage,name):
    spec=importlib.util.spec_from_file_location(name, BASE/("TTC-R"+stage)/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return module

class ConsolidationTests(unittest.TestCase):
    def test_register_sequence(self):
        r=rows("REGISTER.md","F")
        self.assertEqual([c[0].strip() for c in r],["F%02d"%i for i in range(1,175)])
        self.assertTrue(all(len(c)==6 and all(x.strip() for x in c) for c in r))

    def test_traceability_sequence(self):
        r=rows("TRACEABILITY.md","TR")
        self.assertEqual([c[0].strip().split()[0] for c in r],["TR%02d"%i for i in range(1,63)])
        self.assertTrue(all(len(c)==6 and all(x.strip() for x in c) for c in r))

    def test_exact_historical_coverage(self):
        actual=set()
        for stage,count in COUNTS.items():
            qualified=[]
            by_name={}
            for p in sorted((BASE/("TTC-R"+stage)).glob("test_*.py")):
                tree=ast.parse(p.read_text(encoding="utf-8"))
                for cls in tree.body:
                    if isinstance(cls,ast.ClassDef):
                        for n in cls.body:
                            if isinstance(n,ast.FunctionDef) and n.name.startswith("test_"):
                                key=(stage,p.stem,cls.name,n.name)
                                qualified.append(key)
                                by_name.setdefault(n.name,[]).append(key)
            self.assertEqual(len(qualified),count,stage)
            self.assertEqual(len(set(qualified)),count,stage)
            actual.update(qualified)
        refs=set()
        for row in rows("TRACEABILITY.md","TR"):
            for stage,segment in re.findall(r"R(\d{2})\s*:\s*([^;]+)",row[3]):
                for module,name in re.findall(r"(?:(test_\w+)\.)?\b(test_\w+)\b",segment):
                    matches={key for key in actual if key[0]==stage and key[3]==name and (not module or key[1]==module)}
                    self.assertEqual(len(matches),1,(stage,module,name,matches))
                    refs.update(matches)
        self.assertEqual(len(actual),398)
        self.assertEqual(refs,actual)

    def test_flaw_references(self):
        refs=set()
        for row in rows("TRACEABILITY.md","TR"):
            for a,b in re.findall(r"F(\d+)(?:[–-]F(\d+))?",row[4]):
                refs.update(range(int(a),int(b or a)+1))
        self.assertEqual(refs,set(range(1,175)))

    def test_gravity_gates(self):
        r=rows("GRAVITY-GATES.md","G")
        self.assertEqual([c[0].strip() for c in r],["G%02d"%i for i in range(1,12)])
        self.assertTrue(all(len(c)==3 and all(x.strip() for x in c) for c in r))

    def check_blobs(self,name,count):
        records=manifest(name)
        self.assertEqual(len(records),count)
        self.assertEqual(len({p for p,h in records}),count)
        for p,h in records:
            with self.subTest(path=p):
                self.assertRegex(h,r"^[a-f0-9]{40}$")
                self.assertEqual(git_blob(BASE/p),h)
        return {p for p,h in records}

    def test_historical_blobs(self):
        self.check_blobs("tested-source-blobs.txt",26)

    def test_delivery_blobs(self):
        self.check_blobs("delivery-blobs-R14-R17.txt",32)
        self.check_blobs("../TTC-R18/delivery-blobs.txt",8)
        self.check_blobs("../TTC-R19/delivery-blobs.txt",8)
        self.check_blobs("../TTC-R20/delivery-blobs.txt",11)
        self.check_blobs("../TTC-R21/delivery-blobs.txt",26)
        self.check_blobs("../TTC-R22/delivery-blobs-provisional.txt",40)

    def test_delivery_completeness(self):
        expected=set()
        for stage,names in DELIVERIES.items():
            files=(*names,"TTC-R"+stage+"-REGISTER-OF-FLAWS.md","run_benchmark.py","requirements.txt","test-results.txt","benchmark-results.json")
            for name in files:
                path="TTC-R"+stage+"/"+name
                expected.add(path)
                self.assertTrue((BASE/path).is_file() and (BASE/path).stat().st_size>0,path)
        self.assertEqual(expected,{p for p,h in manifest("delivery-blobs-R14-R17.txt")+manifest("../TTC-R18/delivery-blobs.txt")+manifest("../TTC-R19/delivery-blobs.txt")+manifest("../TTC-R20/delivery-blobs.txt")+manifest("../TTC-R21/delivery-blobs.txt")})

        # R22 provisional delivery is checked independently; a missing original
        # benchmark must keep the consolidation gate red.
        folder=BASE/"TTC-R22"
        expected22={"ttc_dynamics.py","test_dynamics.py","run_benchmark.py","benchmark-results.json","test-results.txt","TTC-R22-DYNAMICS.md"}
        for module in ("stability","collapse","refinement","multimode","baryons","observables","compatibility"):
            prefix="baryon" if module=="baryons" else module
            expected22.update({f"ttc_{module}.py",f"test_{module}.py",f"{prefix}-benchmark.json",f"{prefix}-test-results.txt",f"TTC-R22-{module.upper()}.md"})
        provisional={p for p,h in manifest("../TTC-R22/delivery-blobs-provisional.txt")}
        self.assertEqual(provisional,{"TTC-R22/"+n for n in expected22-{"stability-benchmark.json"}})
        missing=sorted(n for n in expected22 if not (folder/n).is_file() or (folder/n).stat().st_size==0)
        self.assertFalse(missing, "R22 original delivery missing: "+", ".join(missing))
        self.assertEqual(self.check_blobs("../TTC-R22/delivery-blobs.txt",41),{"TTC-R22/"+n for n in expected22})

    def test_historical_logs(self):
        for stage in DELIVERIES:
            log=(BASE/("TTC-R"+stage)/("combined-test-results.txt" if stage=="21" else "test-results.txt")).read_text(encoding="utf-8")
            self.assertRegex(log,r"(?m)^Ran "+str(COUNTS[stage])+r" tests? in ")
            self.assertRegex(log,r"(?m)^OK$")
            self.assertEqual(set(re.findall(r"(?m)^(test_\w+)\s+\(.*\)\s+\.\.\. ok\s*$",log)),set(methods(stage)))

    def test_dependencies(self):
        ref=set((BASE/"TTC-R07"/"requirements.txt").read_text().splitlines())
        self.assertEqual(ref,{"numpy==2.3.5","sympy==1.14.0","scipy==1.17.0"})
        for stage in DELIVERIES:
            self.assertEqual(set((BASE/("TTC-R"+stage)/"requirements.txt").read_text().splitlines()),ref)

    def compare_json(self,a,b,path=""):
        if isinstance(a,dict):
            self.assertIsInstance(b,dict,path)
            self.assertEqual(set(a),set(b),path)
            for k in a:self.compare_json(a[k],b[k],path+"/"+k)
        elif isinstance(a,list):
            self.assertIsInstance(b,list,path)
            self.assertEqual(len(a),len(b),path)
            for i,(x,y) in enumerate(zip(a,b)):self.compare_json(x,y,path+"/"+str(i))
        elif isinstance(a,(float,int)) and not isinstance(a,bool):
            self.assertIsInstance(b,(int,float),path)
            self.assertTrue(math.isfinite(a) and math.isfinite(b),path)
            if path.endswith(("/nodes","/fine_nodes")):
                # Adaptive mesh counts are diagnostics, not invariants.
                self.assertGreater(b,0,path)
            else:
                # Eigenvector signs are arbitrary. Compare absolute charges.
                if "/q/" in path:a,b=abs(a),abs(b)
                self.assertTrue(math.isclose(a,b,rel_tol=2e-6,abs_tol=0.0 if 0<abs(a)<1e-20 else 1e-8),(path,a,b))
        else:self.assertEqual(a,b,path)

    def test_benchmark_reproduction(self):
        for stage in DELIVERIES:
            with self.subTest(stage=stage):
                folder=BASE/("TTC-R"+stage)
                expected=json.loads((folder/"benchmark-results.json").read_text())
                if stage=="21":
                    expected={name:json.loads((folder/name).read_text()) for name in ("benchmark-results.json","gpp-benchmark.json","tf-benchmark.json","interacting-growth-benchmark.json","viability-benchmark.json")}
                run=subprocess.run([sys.executable,"run_benchmark.py"],cwd=folder,capture_output=True,text=True,check=True,timeout=120)
                actual=json.loads(run.stdout)
                self.compare_json(expected,actual)
                if stage=="21":
                    self.assertTrue(actual["viability-benchmark.json"]["galaxy_rejected"])
                    self.assertFalse(actual["viability-benchmark.json"]["observationally_viable"])
                    self.assertFalse(actual["interacting-growth-benchmark.json"]["observational_validation"])
                if stage=="14":
                    self.assertLess(actual["max_constraint_error"],2e-10)
                    self.assertLess(actual["max_charge_error"],2e-9)
                if stage=="20":
                    self.assertFalse(actual["full_joint_likelihood"])
                    self.assertFalse(actual["galactic_lensing_validated"])
                    for floor, result in actual["rotation"].items():
                        self.assertTrue(result["free"]["core_rejected"])
                        self.assertTrue(result["restricted"]["core_rejected"])
                        self.assertLess(result["free"]["m_eV"], actual["conditional_FDM_limit_eV"])
                        self.assertGreaterEqual(result["restricted"]["m_eV"], actual["conditional_FDM_limit_eV"])
                if stage=="19":
                    self.assertGreater(actual["rows"][0]["power_ratio"],.999)
                    self.assertLess(actual["rows"][-1]["power_ratio"],.5)
                    self.assertTrue(all(x["limits"]["H_over_m"]<=.01 and x["limits"]["k_over_am"]<=.1 and x["limits"]["aH_over_k"]<=.1 for x in actual["rows"]))
                if stage=="18":
                    self.assertLess(actual["coupled"]["max_constraint"],2e-9)
                    self.assertLess(actual["coupled"]["max_charge_error"],2e-8)
                    for osc in actual["oscillators"]:
                        self.assertLess(osc["max_constraint"],2e-8)
                    self.assertTrue(all(a["max_H_relative_error"]>b["max_H_relative_error"] for a,b in zip(actual["oscillators"],actual["oscillators"][1:])))
                if stage=="17":
                    self.assertLess(abs(actual["base"]["virial"]),1e-7)
                    self.assertLess(actual["base"]["max_collocation_residual"],1.1e-8)

    def test_cross_module_spectrum(self):
        g=load("14","ttc_gravity"); n=load("15","ttc_newton"); m=load("12","ttc_matter")
        masses,strengths,V,K,H,q=n.modes(cg=.2,ct=.3)
        m12,V12=m.spectrum()
        np.testing.assert_allclose(masses,m12)
        np.testing.assert_allclose(masses**2,np.linalg.eigvalsh(g.Model().hessian_vacuum())[1:])
        Mpl=2.; G=1/(8*np.pi*Mpl**2)
        masses,strengths,*_=n.modes(cg=.2,ct=.3,Mpl=Mpl)
        r=np.geomspace(.02,10,40)
        np.testing.assert_allclose(n.exterior(r,masses,strengths,Mpl=Mpl)["D"],m.force_ratio(r,m12,V12,m.coupling(.2,.3),G=G))

    def test_cross_module_stress(self):
        g=load("14","ttc_gravity"); s=load("17","ttc_selfgrav")
        rng=np.random.default_rng(13)
        for gamma,T,dp,dT in rng.uniform(.1,1.2,(30,4)):
            U=g.Model().potential([gamma,0,T])
            self.assertAlmostEqual(U,s.potential(gamma,T))
            rho,pr,pt=s.spherical_stress(gamma,dp,dT,T,0,0,1)
            self.assertAlmostEqual(rho+pr+2*pt,-2*U)

    def test_cross_module_lensing(self):
        n=load("15","ttc_newton"); l=load("16","ttc_lensing")
        m,zeta,*_=n.modes(cg=.2,ct=.3)
        for r in np.geomspace(.05,30,30):
            d=n.exterior(r,m,zeta)
            self.assertAlmostEqual(d["Gdyn"]*8*np.pi,l.mass_ratio(r,m,zeta))
            self.assertAlmostEqual(d["lens_sum"],-2/(8*np.pi*r))
            self.assertAlmostEqual(l.shell_deflection(r,r,m,[0,0],1,G=1/(8*np.pi)),l.point_deflection(r,1,1/(8*np.pi)))

if __name__=="__main__":
    unittest.main(verbosity=2)
