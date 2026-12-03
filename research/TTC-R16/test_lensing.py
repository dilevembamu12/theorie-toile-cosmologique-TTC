import unittest
import numpy as np
import sympy as s
from scipy.integrate import quad
from ttc_lensing import *

class LensingTests(unittest.TestCase):
    def test_conformal_null(self):
        a,b,c=s.symbols('a b c'); self.assertEqual(s.expand((a+c)+(b-c)-a-b),0)

    def test_point_bending_integral(self):
        for b in (.3,1,5):
            num=quad(lambda z:2*b/(b*b+z*z)**1.5,-np.inf,np.inf)[0]
            self.assertAlmostEqual(num,point_deflection(b,1),places=10)

    def test_shapiro_integral(self):
        self.assertAlmostEqual(shapiro(2,3,7,5),quad(lambda z:10/np.hypot(z,2),-3,7)[0],places=10)

    def test_einstein_ring(self):
        theta=einstein_angle(2,100,200,100,G=.001)
        self.assertAlmostEqual(theta,point_deflection(100*theta,2,.001)/2)

    def test_mass_discrepancy(self):
        self.assertAlmostEqual(mass_ratio(1,[0],[.5]),1.5)
        self.assertEqual(mass_ratio(1,[2],[0]),1)
        self.assertGreater(mass_ratio(1,[1],[.5]),mass_ratio(2,[1],[.5]))

    def test_stress_conservation_symbolic(self):
        r,m,Q=s.symbols('r m Q',positive=True); u=Q*s.exp(-m*r)/r
        rho=(s.diff(u,r)**2+m*m*u*u)/2; pr=(s.diff(u,r)**2-m*m*u*u)/2; pt=-rho
        self.assertEqual(s.simplify(s.diff(pr,r)+2*(pr-pt)/r),0)
        self.assertEqual(s.simplify(rho+pr+2*pt+m*m*u*u),0)

    def test_exterior_mass_integral(self):
        for r in (1,2,8):
            mass,_,_,_=shell_mass(r,1,[.3,1],[.2,.1],1)
            num=1+quad(lambda x:4*np.pi*x*x*stress(x,[.3,1],[.2,.1])[0],1,r)[0]
            self.assertAlmostEqual(mass,num,places=11)

    def test_pressure_metric_source(self):
        for r in (1,2,8):
            M,D,L,_=shell_mass(r,1,[.3,1],[.2,.1],1)
            pr=stress(r,[.3,1],[.2,.1])[1]
            self.assertAlmostEqual(D,M+4*np.pi*r**3*pr,places=11)
            self.assertAlmostEqual(L,(M+D)/2,places=11)

    def test_mass_order_and_limit(self):
        M,D,L,I=shell_mass(np.linspace(1,15,100),1,[.3],[.2],1)
        self.assertTrue(np.all(M<L)); self.assertTrue(np.all(L<I)); self.assertTrue(np.all(I<D))
        self.assertAlmostEqual(shell_mass(100,1,[.3],[.2],1)[0],I)

    def test_massless_scalar_tail(self):
        M,D,L,I=shell_mass(2,1,[0],[.2],1)
        self.assertAlmostEqual(D,I); self.assertAlmostEqual(L,I-np.pi*.04/2)

    def test_deflection_zero_scalar(self):
        self.assertAlmostEqual(shell_deflection(2,1,[.3],[0],1,G=.001),point_deflection(2,1,.001))

    def test_deflection_scalar_tail(self):
        b=2; R=1; m=[.3]; Q=[.2]; G=.001
        _,_,_,I=shell_mass(b,R,m,Q,1)
        alpha=shell_deflection(b,R,m,Q,1,G)
        self.assertGreater(alpha,point_deflection(b,1,G)); self.assertLess(alpha,point_deflection(b,I,G))
        expected=2*G*b*quad(lambda z:shell_mass(np.hypot(b,z),R,m,Q,1)[2]/np.hypot(b,z)**3,-np.inf,np.inf)[0]
        self.assertAlmostEqual(alpha,expected,places=12)

    def test_invalid_geometry(self):
        for call in (lambda:point_deflection(0,1),lambda:shapiro(1,-1,2,1),lambda:einstein_angle(1,0,2,1),lambda:shell_deflection(.5,1,[.3],[.2],1)):
            with self.assertRaises(ValueError):call()

if __name__=='__main__': unittest.main(verbosity=2)
