import unittest
import numpy as np
import sympy as s
from ttc_energy import *


class EnergyTests(unittest.TestCase):
    def test_trace_reverse_symbolic(self):
        D=s.Matrix(3,4,s.symbols('d0:12')); g=s.diag(-1,1,1,1); U=s.Symbol('U')
        M=D.T*D; S=M-g*(s.trace(g*M)/2+U)
        self.assertEqual(s.simplify(S-g*s.trace(g*S)/2-M-g*U),s.zeros(4))

    def test_rho_pressure_flux(self):
        p=np.array([1.,2.,3.]); d=np.arange(9.).reshape(3,3)/3; U=.7
        K=p@p/2; G=np.sum(d*d)/2; S=stress(p,d,U)
        self.assertAlmostEqual(S[0,0],K+G+U)
        self.assertAlmostEqual(np.trace(S[1:,1:])/3,K-G/3-U)
        np.testing.assert_allclose(-S[0,1:],-p@d)

    def test_nec_random(self):
        rng=np.random.default_rng(10)
        for _ in range(500):
            p,d=rng.normal(size=3),rng.normal(size=(3,3)); k=rng.normal(size=3); k/=np.linalg.norm(k); k=np.r_[1.,k]
            val=k@stress(p,d,rng.uniform(-2,2))@k
            self.assertAlmostEqual(val,np.linalg.norm(p+d@k[1:])**2,places=10)
            self.assertGreaterEqual(val,-1e-11)

    def test_wec_dec_random_observers(self):
        rng=np.random.default_rng(11)
        for _ in range(1000):
            p,d=rng.normal(size=3),rng.normal(size=(3,3)); U=rng.uniform(0,4); b=rng.normal(size=3); n=np.r_[np.sqrt(1+b@b),b]
            S=stress(p,d,U); rho,margin,sec=contractions(S,n)
            self.assertGreaterEqual(rho,-1e-10); self.assertGreaterEqual(margin,-1e-9)
            self.assertAlmostEqual(sec,np.linalg.norm(p*n[0]+d@b)**2-U,places=9)

    def test_null_flux_saturation(self):
        S=stress([1,0,0],[[1,0,0],[0,0,0],[0,0,0]],0)
        self.assertEqual(contractions(S,[1,0,0,0])[:2],(1.,0.))

    def test_negative_potential(self):
        S=stress([0,0,0],np.zeros((3,3)),-1)
        self.assertEqual(contractions(S,[1,0,0,0])[0],-1)
        self.assertEqual(np.array([1,1,0,0])@S@np.array([1,1,0,0]),0)

    def test_static_radial_pressures(self):
        S=stress([0,0,0],[[2,0,0],[1,0,0],[0,0,0]],.75)
        np.testing.assert_allclose(np.diag(S),[3.25,1.75,-3.25,-3.25])
        self.assertAlmostEqual(np.trace(S),-1.5)

    def test_active_source_cancellation(self):
        rng=np.random.default_rng(13)
        for _ in range(100):
            p,d=rng.normal(size=3),rng.normal(size=(3,3)); U=rng.uniform(0,1); S=stress(p,d,U)
            self.assertAlmostEqual(np.trace(S),2*p@p-2*U,places=11)

    def test_homogeneous_eos(self):
        for K,U,w in [(0,1,-1),(1,0,1),(1,1,0),(.5,1,-1/3)]:
            self.assertAlmostEqual(eos(K,U),w)
            self.assertEqual(4*K-2*U<0,w< -1/3)
        with self.assertRaises(ValueError): eos(0,0)

    def test_vacuum(self):
        np.testing.assert_allclose(gradient([1,0,0]),0)
        self.assertEqual(potential([1,0,0]),0)
        np.testing.assert_equal(stress([0,0,0],np.zeros((3,3)),0),np.zeros((4,4)))

    def test_positive_stationary_saddle(self):
        u=np.array([0.,0.,.5]); np.testing.assert_equal(gradient(u),0)
        self.assertEqual(potential(u),.25)
        eps=1e-5; d=np.array([eps,0,0]); self.assertAlmostEqual((gradient(u+d)[0]-gradient(u-d)[0])/(2*eps),-1.,places=8)
        self.assertEqual(eos(0,potential(u)),-1.)

    def test_saddle_solution_and_instability(self):
        t,z,rho,w,Q=homogeneous(.3,[0,0,.5,0,0,0]); np.testing.assert_allclose(rho,.25,atol=1e-13); np.testing.assert_allclose(w,-1)
        t,z,rho,w,Q=homogeneous(.3,[.001,0,.5,0,0,0]); self.assertGreater(np.max(z[0]),.5)
        self.assertLess(rho[-1],rho[0])

    def test_balance_and_charge(self):
        for H in (-.05,0,.1):
            t,z,rho,w,Q=homogeneous(H,[1.1,.1,.08,.02,.2,-.03],end=5)
            self.assertLess(np.max(np.abs(rho-rho[0]-z[6])),1e-10)
            self.assertLess(np.max(np.abs(Q-Q[0])),1e-10)
            self.assertTrue(np.all(np.abs(w)<=1+1e-12))

    def test_rotating_state_not_dark_energy(self):
        for Omega in (.01,.1,1,10):
            r=np.sqrt(1+Omega**2); T=-.5*(r*r-1); K=.5*r*r*Omega**2; U=potential([r,0,T]);
            np.testing.assert_allclose(gradient([r,0,T]),[r*Omega**2,0,0],atol=1e-10)
            self.assertGreater(eos(K,U),1/3)

if __name__=='__main__': unittest.main(verbosity=2)
