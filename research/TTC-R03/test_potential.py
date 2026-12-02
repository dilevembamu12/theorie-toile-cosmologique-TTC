import unittest
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import minimize
from ttc_potential import *

class PotentialTests(unittest.TestCase):
    def test_completion(self):
        self.assertEqual(sp.simplify(U-b*(t-T_star)**2/2-F),0)

    def test_original_mapping(self):
        self.assertEqual(sp.expand(U.subs({h:0,d:l*w})-(a*(s-v*v)**2/4+b*(t-w)**2/2+l*t*s)),0)

    def test_revised_mapping(self):
        self.assertEqual(sp.simplify(F.subs({h:v*v,d:0})-A*(s-v*v)**2/4),0)

    def test_gradient_trough(self):
        self.assertEqual(sp.simplify(sp.diff(U,t).subs(t,T_star)),0)
        for z in (x,y):
            self.assertEqual(sp.simplify(sp.diff(U,z).subs(t,T_star)-z*(A*s-B)),0)

    def test_axis_hessian(self):
        self.assertEqual(sp.simplify(H.subs({x:0,y:0,t:w+l*h/b})-sp.diag(-B,-B,b)),sp.zeros(3))

    def test_circle_hessian(self):
        p = sp.Symbol('p', positive=True)
        hc = H.subs({x:p,y:0,t:w-l*(p*p-h)/b})
        hc = hc.subs(d,(a*v*v-2*l*l*h/b-A*p*p)/2)
        target = sp.Matrix([[2*a*p*p,0,2*l*p],[0,0,0],[2*l*p,0,b]])
        self.assertEqual(sp.simplify(hc-target),sp.zeros(3))
        self.assertEqual(sp.simplify(target.extract([0,2],[0,2]).det()-2*p*p*b*A),0)

    def test_b_positive_branches(self):
        for aa,bb,expected in [(2,1,('saddle','min')),(2,-1,('min',None)),(2,0,('min',None)),(-2,-1,('min','saddle')),(-2,1,('saddle',None)),(-2,0,('saddle',None)),(0,1,('saddle',None)),(0,-1,('min',None))]:
            p = Potential(aa,1,0,1,d=Q(aa-bb,2))
            st = p.stationary()
            self.assertEqual((st['axis'][0],st.get('circle',(None,))[0]),expected)
            self.assertEqual(p.bounded_below(),aa>0 or aa==0 and bb<=0)

    def test_b_negative_branches(self):
        for aa,bb,expected in [(-2,1,('max',None)),(-2,-1,('saddle','max')),(-2,0,('max',None)),(2,0,('saddle',None)),(2,1,('max','saddle'))]:
            p = Potential(aa,-1,0,1,d=Q(aa-bb,2))
            st = p.stationary()
            self.assertEqual((st['axis'][0],st.get('circle',(None,))[0]),expected)
            self.assertFalse(p.bounded_below())

    def test_critical_trough(self):
        p = Potential.revised(2,1,1,1)
        self.assertEqual(p.reduced()[:2],(0,0))
        self.assertEqual(p.stationary()['trough'][0],'min')
        for ss in (0,1,4,100): self.assertEqual(p.energy(ss,p.trough(ss)),0)
        self.assertTrue(p.bounded_below())

    def test_negative_beta_critical_trough(self):
        p = Potential.revised(-2,-1,1,1)
        self.assertEqual(p.stationary()['trough'][0],'max')
        self.assertFalse(p.bounded_below())

    def test_zero_beta_coupled(self):
        p = Potential.revised(2,0,1,1,2)
        self.assertEqual(p.stationary()['circle'],('saddle',1,2))
        self.assertFalse(p.bounded_below())
        self.assertEqual(Potential.original(2,0,1,1).stationary()['axis'][0],'split_by_B_of_T')
        self.assertGreater(p.energy(2,100),p.energy(2,-100))

    def test_zero_beta_uncoupled(self):
        self.assertEqual(Potential.revised(2,0,0,1).stationary()['cylinder'][0],'min')
        self.assertEqual(Potential.revised(-2,0,0,1).stationary()['cylinder'][0],'max')
        self.assertEqual(Potential.revised(0,0,0,1).stationary()['all'][0],'flat')

    def test_barrier(self):
        p = Potential.revised(1,1,1,1)
        self.assertEqual(p.barrier(),0.25)
        self.assertEqual(p.energy(1,p.trough(1))-p.energy(0,p.trough(0)),p.barrier())
        self.assertLess(p.energy(4,p.trough(4)),p.energy(0,p.trough(0)))

    def test_continuous_transition(self):
        for bb in (0.01,0.1,1):
            p = Potential(2,1,0,1,d=(2-bb)/2)
            _,ss,tt = p.stationary()['circle']
            self.assertAlmostEqual(ss,bb/2)
            self.assertAlmostEqual(p.energy(ss,tt)-p.energy(0,p.trough(0)),-bb**2/8)

    def test_numeric_minimization(self):
        rng = np.random.default_rng(20261203)
        models = [Potential.original(2,3,0.4,1.2,0.2),Potential.original(2,3,0.4,1.2,5),Potential.revised(2,3,0.4,1.2,0.2)]
        for p in models:
            aa,bb,_ = p.reduced()
            ss = max(0,bb/aa)
            tt = p.trough(ss)
            for x0 in rng.normal(size=(8,3)):
                res = minimize(lambda z:p.energy(z[0]**2+z[1]**2,z[2]),x0,method='BFGS',options={'gtol':1e-7})
                self.assertLess(np.linalg.norm(res.jac),1e-5)
                self.assertAlmostEqual(res.fun,p.energy(ss,tt),places=8)
                self.assertAlmostEqual(res.x[0]**2+res.x[1]**2,ss,places=5)

    def test_runaway_numeric(self):
        p = Potential.revised(1,1,1,1)
        vals = [p.energy(ss,p.trough(ss)) for ss in (2,4,8,16)]
        self.assertTrue(all(u>z for u,z in zip(vals,vals[1:])))
        self.assertLess(vals[-1],-50)

if __name__ == '__main__':
    unittest.main(verbosity=2)
