import cmath
import math
import unittest
from ttc_geometry import *

class GeometryTests(unittest.TestCase):
    def test_flat_reference(self):
        h, scalar, kretschmann = invariants(f0)
        self.assertEqual(h, s.zeros(2))
        self.assertEqual((scalar, kretschmann), (0, 0))

    def test_exponential_singular(self):
        h, scalar, kretschmann = invariants(f_bad)
        self.assertEqual(h, s.Matrix([[0, b/r], [b/r, b**2]]))
        self.assertEqual(scalar, -2*b**2)
        self.assertEqual(s.simplify(kretschmann-4*(b**4+2*b**2/r**2)), 0)
        self.assertEqual(s.limit(kretschmann.subs(b, 1), r, 0, dir='+'), s.oo)

    def test_circumference(self):
        self.assertEqual(s.limit(f_bad/r, r, 0, dir='+'), s.exp(b*t))
        self.assertEqual(s.limit(f_good/r, r, 0, dir='+'), 1)

    def test_cartesian_axis(self):
        g = cartesian_metric()
        self.assertEqual(g.subs({x:0,y:0}), s.eye(3))
        for coord in (x,y,t):
            self.assertEqual(g.diff(coord).subs({x:0,y:0}), s.zeros(3))

    def test_cartesian_determinant(self):
        g = cartesian_metric()
        self.assertEqual(s.expand(g.det()-1-q*(x*x+y*y)), 0)
        v = s.Matrix([x,y,0])
        self.assertEqual(s.simplify(g*v-v), s.zeros(3,1))
        a = s.Matrix([-y,x,0])
        self.assertEqual(s.simplify(g*a-(1+q*(x*x+y*y))*a), s.zeros(3,1))

    def test_polar_pullback(self):
        p = s.Symbol('p', real=True)
        J = s.Matrix([r*s.cos(p),r*s.sin(p),t]).jacobian((r,p,t))
        g = cartesian_metric().subs({x:r*s.cos(p),y:r*s.sin(p)})
        self.assertEqual(s.simplify(J.T*g*J-s.diag(1,f_good**2,1)), s.zeros(3))

    def test_regular_curvature(self):
        h, scalar, kretschmann = invariants(f_good)
        self.assertEqual(h.applyfunc(lambda a:s.limit(a,r,0,dir='+')),s.diag(3*q,0))
        self.assertEqual(s.simplify(s.limit(scalar,r,0,dir='+')+6*q),0)
        self.assertEqual(s.simplify(s.limit(kretschmann,r,0,dir='+')-36*q*q),0)

    def test_positivity(self):
        for xx,yy,tt,kk,zz in [(0,0,0,1,1),(2,-1,3,0,1),(1,2,-3,2,-1)]:
            g = cartesian_metric().subs({x:xx,y:yy,t:tt,k:kk,z:zz})
            self.assertTrue(all(float(a)>0 for a in g.eigenvals()))

    def test_windings(self):
        for n in (-3,-1,0,1,2,4):
            self.assertEqual(winding([cmath.exp(2j*math.pi*n*j/128) for j in range(128)]),n)

    def test_no_half_winding(self):
        self.assertAlmostEqual(abs(cmath.exp(1j*math.pi)-1),2)
        with self.assertRaises(ValueError): winding([1+0j,-1+0j,1j])
        with self.assertRaises(ValueError): winding([1+0j,0j,1j])

    def test_derrick(self):
        a, eg, ep = s.symbols('a eg ep', positive=True)
        energy = a*eg+a**3*ep
        self.assertEqual(s.diff(energy,a).subs(a,1),eg+3*ep)
        self.assertTrue((eg+3*ep).is_positive)

if __name__ == '__main__':
    unittest.main(verbosity=2)
