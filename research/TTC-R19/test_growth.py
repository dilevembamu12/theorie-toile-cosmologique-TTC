import unittest
import numpy as np
import sympy as s
from scipy.special import spherical_jn,spherical_yn
from ttc_growth import *

class GrowthTests(unittest.TestCase):
    def test_hessian_symbolic(self):
        X,Y,T=s.symbols('X Y T'); D=X*X+Y*Y-1
        U=1.5*D**2/4+T*T/2+.5*T*D
        H=s.lambdify((X,Y,T),s.hessian(U,(X,Y,T)),'numpy')
        np.testing.assert_allclose(hessian([.7,.2,.4]),H(.7,.2,.4))
    def test_vacuum_spectrum(self):
        np.testing.assert_allclose(np.linalg.eigvalsh(hessian([1,0,0])),[0,2-np.sqrt(2),2+np.sqrt(2)])
    def test_density_vacuum(self):
        self.assertEqual(density_pressure_perturbation([0]*3,[0]*3,[1,2,3],[4,5,6],.1),(0.,0.))
    def test_density_linearization(self):
        p=np.array([.2,.4,.6]); dp=np.array([.1,-.2,.3]); u=np.array([.2,.3,.5]); du=np.array([.1,.4,-.2]); P=.3; h=1e-6
        def stress(e):
            K=np.dot(p+e*dp,p+e*dp)/(2*(1+2*e*P)); U=np.dot(u+e*du,u+e*du)/2
            return np.array([K+U,K-U])
        np.testing.assert_allclose(density_pressure_perturbation(p,u,du,dp,P),(stress(h)-stress(-h))/(2*h),atol=1e-10)
    def test_jeans_balance(self):
        a=.3;m=1e6;k=jeans(a,m); self.assertAlmostEqual(k**4/(4*m*m*a**4),1.5*.3*a**-3)
    def test_jeans_scaling(self):
        self.assertAlmostEqual(jeans(.0625,4e6)/jeans(1,1e6),1.)
    def test_eds_growth(self):
        r=growth(0,1e6,Om=1); np.testing.assert_allclose(r['dm'],r['a'],rtol=1e-8)
    def test_pressureless_limit(self):
        r=growth(300,1e6,pressure=False); o=growth(0,1e6); np.testing.assert_allclose(r['dm'],o['dm'])
    def test_zero_scalar_fraction(self):
        np.testing.assert_allclose(relative_power(500,1e6,0),1.,rtol=1e-8)
    def test_large_scale_limit(self):
        self.assertGreater(relative_power(30,1e6)[-1],.999)
    def test_small_scale_suppression(self):
        self.assertLess(relative_power(1500,1e6)[-1],.5)
    def test_exact_eds_scalar(self):
        k=600.;m=1e6; r=growth(k,m,1.,Om=1); x=k*k/(m*np.sqrt(r['a'])); x0=x[0]
        def basis(x):return np.array([x*spherical_jn(2,x),x*spherical_yn(2,x)])
        b=basis(x0); d=-x0/2*(np.array([spherical_jn(2,x0),spherical_yn(2,x0)])+x0*np.array([spherical_jn(2,x0,True),spherical_yn(2,x0,True)]))
        c=np.linalg.solve(np.vstack([b,d]),[r['a'][0]]*2)
        np.testing.assert_allclose(r['ds'],c@basis(x),rtol=2e-7,atol=1e-9)
    def test_refinement(self):
        r=growth(1000,1e6); o=growth(1000,1e6,rtol=1e-12,atol=1e-14); np.testing.assert_allclose(r['dm'],o['dm'],rtol=1e-7,atol=1e-9)
    def test_mass_units_and_core(self):
        self.assertTrue(60<physical_jeans(1,1e-22)<80)
        self.assertAlmostEqual(core_mass(2e-22,1)/core_mass(1e-22,1),.25)
        self.assertAlmostEqual(core_mass(1e-22,2)/core_mass(1e-22,1),.5)
    def test_domain(self):
        for k,m in [(1,1e6),(1e5,1e6),(100,100)]:
            with self.assertRaises(ValueError):growth(k,m)
    def test_invalid(self):
        for kw in [dict(k=-1,m=1e6),dict(k=30,m=0),dict(k=30,m=1e6,fs=1.1)]:
            with self.assertRaises(ValueError):growth(**kw)

if __name__=='__main__':unittest.main(verbosity=2)
