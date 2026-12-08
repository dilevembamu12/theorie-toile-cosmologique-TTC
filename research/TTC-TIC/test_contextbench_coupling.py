import math,unittest
from contextbench_coupling import energy,gradient,step,assess,candidates
from contextbench_phase import Cycle
class Coupling(unittest.TestCase):
    def setUp(self):
        self.d={"invoice":"invoice","tax":"tax","bad":"tax","unknown":"tax"}
        self.dep={"invoice":["tax"],"tax":[],"bad":[]}
        self.v={"invoice":"v1","tax":"v1","bad":"v2","unknown":"v1"}
    def test_formula(self):self.assertAlmostEqual(energy(.5,.5,math.pi,2),3.25)
    def test_acyclic(self):self.assertEqual(energy(.5,.5,None,0),energy(.5,.5,None,4))
    def test_gradient(self):
        z=[.4,.6,1.1];g=gradient(*z,2);e=1e-6
        for i in range(3):
            a=z.copy();b=z.copy();a[i]+=e;b[i]-=e
            self.assertAlmostEqual(g[i],(energy(*a,2)-energy(*b,2))/(2*e),places=7)
    def test_descent(self):
        for k in (0,.25,1,4):
            for x in (0,.5,1):
                for c in (0,.5,1):
                    for phi in (0,.5,2,math.pi):
                        nxt=step(x,c,phi,k)
                        self.assertLessEqual(energy(*nxt,k),energy(x,c,phi,k)+1e-12)
                        self.assertTrue(0<=nxt[0]<=1 and 0<=nxt[1]<=1)
    def test_nonseparable(self):
        def cross(k):return energy(1,1,1,k)-energy(1,0,1,k)-energy(0,1,1,k)+energy(0,0,1,k)
        self.assertAlmostEqual(cross(0),0);self.assertGreater(cross(2),0)
    def test_rank(self):
        r=candidates("invoice tax",self.d,["invoice"],self.dep,"v1",self.v,[],2)
        self.assertEqual([x["path"] for x in r["ranked"]],["tax"])
        self.assertGreater(r["ranked"][0]["gain"],0)
    def test_unknown(self):
        a=assess("tax",self.d,["unknown"],self.dep,"v1",self.v,[])
        self.assertEqual(a["status"],"Unscored");self.assertIsNone(a["energy"])
    def test_guard(self):
        a=assess("tax",self.d,["bad"],self.dep,"v1",self.v,[])
        self.assertEqual(a["status"],"Blocked")
        a=assess("tax",self.d,["invoice"],self.dep,"v1",self.v,["tax"])
        self.assertEqual(a["status"],"Blocked")
    def test_phase_window(self):
        c=Cycle("fixture",4,0,"v1");w={p:[1] for p in self.d}
        a=candidates("invoice tax",self.d,["invoice"],self.dep,"v1",self.v,[],2,cycle=c,tick=0,target=0,windows=w)
        self.assertEqual(a["ranked"],[])
    def test_unknown_phase(self):
        a=assess("invoice tax",self.d,["invoice"],self.dep,"v1",self.v,[],cycle=Cycle("fixture",4,0,"v1"))
        self.assertEqual(a["status"],"Unscored")
    def test_invalid(self):
        with self.assertRaises(ValueError):step(.5,.5,0,4,1)
        with self.assertRaises(ValueError):energy(-1,0,0,1)
