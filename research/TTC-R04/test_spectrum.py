import unittest
import math
import numpy as np
import sympy as s
from ttc_spectrum import *


class SpectrumTests(unittest.TestCase):
    def test_hessian_and_stationarity(self):
        X,Y,T,a,b,l,p,w=s.symbols('X Y T a b l p w', real=True)
        r=X*X+Y*Y-p*p
        U=a*r*r/4+b*(T-w)**2/2+l*(T-w)*r
        sub={X:p,Y:0,T:w}
        self.assertEqual(s.Matrix([s.diff(U,u) for u in (X,Y,T)]).subs(sub),s.zeros(3,1))
        self.assertEqual(s.hessian(U,(X,Y,T)).subs(sub),s.Matrix([[2*a*p*p,0,2*l*p],[0,0,0],[2*l*p,0,b]]))

    def test_trace_and_determinant_symbolic(self):
        a,b,c,z=s.symbols('a b c z', real=True)
        H=s.Matrix([[a,c],[c,b]])
        self.assertEqual(s.expand((z*s.eye(2)-H).det()-(z*z-(a+b)*z+a*b-c*c)),0)

    def test_exact_example(self):
        m,V,H,G=broken_modes(1.5,1,.5,1)
        np.testing.assert_allclose(m,[2-math.sqrt(2),0,2+math.sqrt(2)])
        self.assertAlmostEqual(V[2,2]/V[0,2],math.tan(math.pi/8))

    def test_random_diagonalizations(self):
        rng=np.random.default_rng(20261203)
        for _ in range(500):
            a,b,l,p=rng.uniform(-3,3),rng.uniform(-3,3),rng.uniform(-3,3),rng.uniform(.1,3)
            m,V,H,G=broken_modes(a,b,l,p)
            np.testing.assert_allclose(np.sort(m),np.linalg.eigvalsh(H),rtol=1e-10,atol=1e-10)
            np.testing.assert_allclose(V.T@G@V,np.eye(3),atol=1e-12)
            np.testing.assert_allclose(H@V,G@V@np.diag(m),atol=1e-10)

    def test_stable_random(self):
        rng=np.random.default_rng(42)
        for _ in range(200):
            b,p,A=rng.uniform(.1,4,3); l=rng.uniform(-4,4)
            m,*_=broken_modes(A+2*l*l/b,b,l,p)
            self.assertGreater(m[0],0); self.assertGreater(m[2],0)
            self.assertEqual(m[1],0)

    def test_critical_and_tachyon(self):
        self.assertEqual(broken_modes(2,1,1,1)[0][0],0)
        self.assertLess(broken_modes(1,1,1,1)[0][0],0)
        self.assertLess(broken_modes(1,-1,1,1)[0][0],0)
        self.assertLess(broken_modes(1,0,1,1)[0][0],0)

    def test_near_critical_root(self):
        m,*_=broken_modes(2+1e-12,1,1,1)
        self.assertGreater(m[0],0)
        self.assertAlmostEqual(m[0]*m[2],2*((2+1e-12)-2),places=20)
        self.assertLess(m[0],1e-11)

    def test_decoupling_and_degeneracy(self):
        for a,b in ((1,5),(5,1),(1,2)):
            m,V,H,G=broken_modes(a,b,0,1)
            np.testing.assert_allclose(m,[min(2*a,b),0,max(2*a,b)])
            np.testing.assert_allclose(V.T@H@V,np.diag(m),atol=1e-12)

    def test_extension_and_rotation(self):
        base=broken_modes(1.5,1,.5,1)[0]
        for q in (0,.1,3,100):
            for phi in (0,.2,math.pi/2,2.7):
                m,V,H,G=broken_modes(1.5,1,.5,1,q,phi)
                np.testing.assert_allclose(m,base)
                np.testing.assert_allclose(V.T@G@V,np.eye(3),atol=1e-12)
                np.testing.assert_allclose(H@V,G@V@np.diag(m),atol=1e-12)

    def test_inverse_identification(self):
        a,b,l,p=2.3,3,-.8,1.2
        m,V,H,G=broken_modes(a,b,l,p)
        rebuilt=V@np.diag(m)@V.T
        np.testing.assert_allclose([rebuilt[0,0]/(2*p*p),rebuilt[2,2],rebuilt[0,2]/(2*p)],[a,b,l])

    def test_symmetric_dispersion(self):
        np.testing.assert_equal(symmetric_masses(-2,3),[2,2,3])
        np.testing.assert_equal(symmetric_masses(0,3),[0,0,3])
        self.assertLess(omega_squared(.5,-1),0)
        self.assertEqual(omega_squared(1,-1),0)
        self.assertGreater(omega_squared(2,-1),0)

    def test_effective_kernel(self):
        z,a,b,c=s.symbols('z a b c', positive=True)
        K=s.Matrix([[z+a,c],[c,z+b]])
        kernel=z+a-c*c/(z+b)
        self.assertEqual(s.simplify(K.det()-(z+b)*kernel),0)
        self.assertEqual(s.simplify(s.diff(kernel,z).subs(z,0)-1-c*c/b**2),0)
        self.assertAlmostEqual(effective_kernel(0,3,1,1),2)

    def test_light_limit(self):
        a,b,l,p=1.5,1e6,10,1
        m,*_=broken_modes(a,b,l,p)
        static=2*(a-2*l*l/b)*p*p
        self.assertLess(abs(m[0]-static),2e-8)

    def test_input_validation(self):
        for args in [(1,1,0,0),(1,1,0,1,-1),(1,1,0,1,0,float('nan'))]:
            with self.assertRaises(ValueError): broken_modes(*args)
        with self.assertRaises(ValueError): effective_kernel(0,1,0,1)


if __name__=='__main__':
    unittest.main(verbosity=2)
