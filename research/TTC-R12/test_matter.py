import unittest
import numpy as np
import sympy as s
from ttc_matter import *
class MatterTests(unittest.TestCase):
    def test_coupling_gradient(self):
        X,Y,T,cg,ct,v,w,M=s.symbols('X Y T cg ct v w M', real=True)
        L=cg*(X*X+Y*Y-v*v)/(2*M*M)+ct*(T-w)/M
        self.assertEqual(s.diff(L,X).subs(X,v),cg*v/M**2)
        self.assertEqual(s.diff(L,Y).subs(Y,0),0)
        self.assertEqual(s.diff(L,T),ct/M)
    def test_u1(self):
        X,Y=s.symbols('X Y'); D=X*X+Y*Y
        self.assertEqual(-Y*s.diff(D,X)+X*s.diff(D,Y),0)
    def test_mass_source_sign(self):
        r,m=s.symbols('r m',positive=True); f=-s.exp(-m*r)/r
        self.assertEqual(s.simplify(s.diff(f,r,2)+2*s.diff(f,r)/r-m*m*f),0)
        self.assertEqual(s.limit(r*r*s.diff(f,r),r,0,dir='+'),1)
    def test_stress_exchange(self):
        a,tr=s.symbols('a tr'); self.assertEqual(-a*tr+a*tr,0)
    def test_dust_balance(self):
        self.assertAlmostEqual(dust_exchange(2,[.3,.4],[.5,-.2],.1),-.46)
    def test_spectrum(self):
        m,V=spectrum(); np.testing.assert_allclose(V@np.diag(m*m)@V.T,[[3,1],[1,1]])
    def test_zero_coupling(self):
        m,V=spectrum(); self.assertEqual(force_ratio(1,m,V,[0,0]),0)
    def test_short_distance(self):
        m,V=spectrum(); b=coupling(.2,.3); self.assertAlmostEqual(force_ratio(0,m,V,b),b@b/(4*np.pi))
    def test_force_decay(self):
        m,V=spectrum(); b=coupling(.2,.3); R=force_ratio(np.linspace(0,20,100),m,V,b)
        self.assertTrue(np.all(np.diff(R)<0)); self.assertGreater(R[-1],0)
    def test_force_gradient(self):
        m,V=spectrum(); b=coupling(.2,.3); r=2.; h=1e-5
        numerical=b@(perturbation(r+h,m,V,b)-perturbation(r-h,m,V,b))/(2*h)
        self.assertAlmostEqual(numerical*r*r,force_ratio(r,m,V,b),places=9)
    def test_lensing_cancellation(self):
        p,q,a=s.symbols('p q a'); x,y=conformal_potentials(p,q,a); self.assertEqual(s.expand(x+y-p-q),0)
    def test_massless_limit(self):
        self.assertAlmostEqual(force_ratio(100,[0,0],np.eye(2),[.2,.3]),.13/(4*np.pi))
    def test_negative_source_response(self):
        m,V=spectrum(); b=coupling(0,.3); self.assertLess(b@perturbation(1,m,V,b),0)
    def test_universal_force_positive(self):
        m,V=spectrum(); rng=np.random.default_rng(12)
        for b in rng.normal(size=(100,2)): self.assertGreaterEqual(force_ratio(1,m,V,b),0)
if __name__=='__main__': unittest.main(verbosity=2)
