import unittest
import numpy as np
import sympy as s
from scipy.linalg import eigh
from scipy.integrate import quad
from ttc_newton import modes,kernels,exterior,long_range_bound


class NewtonTests(unittest.TestCase):
    def test_canonical_hessian(self):
        X,Y,T=s.symbols('X Y T'); a,b,l,v,w=s.symbols('a b l v w')
        D=X*X+Y*Y-v*v; tau=T-w; U=a*D*D/4+b*tau*tau/2+l*tau*D
        H=s.hessian(U,(X,T)).subs({X:v,Y:0,T:w})
        self.assertEqual(s.simplify(H-s.Matrix([[2*a*v*v,2*l*v],[2*l*v,b]])),s.zeros(2))

    def test_generalized_modes(self):
        rng=np.random.default_rng(15)
        for f in rng.normal(size=(100,2)):
            m,z,V,K,H,q=modes(xig=f[0],xit=f[1],cg=.2,ct=.3)
            np.testing.assert_allclose(V.T@K@V,np.eye(2),atol=1e-12)
            np.testing.assert_allclose(H@V,K@V@np.diag(m*m),atol=1e-12)
            np.testing.assert_allclose(m*m,eigh(H,K,eigvals_only=True),atol=1e-12)

    def test_charge_sum_rule(self):
        m,z,V,K,H,q=modes(xig=.2,xit=.6,cg=.1,ct=.2)
        b=np.array([-.1,-.1])
        self.assertAlmostEqual(z.sum(),2*b@np.linalg.solve(K,b))

    def test_g0_r12(self):
        m,z,V,K,H,q=modes(cg=.2,ct=.3)
        np.testing.assert_allclose(m*m,[2-np.sqrt(2),2+np.sqrt(2)])
        self.assertAlmostEqual(z.sum(),.26)

    def test_exact_frame_cancellation(self):
        m,z,*_=modes(xig=.2,xit=.6,cg=.2,ct=.3)
        np.testing.assert_array_equal(z,0.)
        self.assertEqual(exterior(1,m,z)['gamma'],1.)

    def test_decoupling(self):
        m,z,*_=modes(); G=1/(8*np.pi); r=np.array([.1,1.,10.]); d=exterior(r,m,z)
        np.testing.assert_allclose(d['v2'],G/r); np.testing.assert_array_equal(d['gamma'],1.)

    def test_yukawa_green(self):
        r,m=s.symbols('r m',positive=True); u=-s.exp(-m*r)/r
        self.assertEqual(s.simplify(s.diff(u,r,2)+2*s.diff(u,r)/r-m*m*u),0)
        self.assertEqual(s.limit(r*r*s.diff(u,r),r,0,dir='+'),1)

    def test_force_is_potential_gradient(self):
        m,z,*_=modes(xig=.2,xit=.6); r=2.; h=1e-5
        n=(exterior(r+h,m,z)['psi']-exterior(r-h,m,z)['psi'])/(2*h)
        self.assertAlmostEqual(n,exterior(r,m,z)['acc'],places=10)

    def test_two_constants(self):
        m,z,*_=modes(cg=.2,ct=.3); d=exterior(1.,m,z)
        self.assertGreater(d['Gdyn'],d['Gpot'])
        self.assertLess(d['gamma'],1.)

    def test_lensing_cancellation(self):
        m,z,*_=modes(xig=.2,xit=.6); r=np.geomspace(.01,100,50); d=exterior(r,m,z)
        np.testing.assert_allclose(d['psi']+d['phi'],-2/(8*np.pi*r),rtol=1e-14)

    def test_gamma_formula(self):
        d=exterior(2.,[.3,2.],[.1,.4]); self.assertAlmostEqual(d['phi']/d['psi'],d['gamma'])
        self.assertAlmostEqual(1-d['gamma'],2*d['S']/(1+d['S']))

    def test_orbit_slope(self):
        m,z,*_=modes(cg=.2,ct=.3); r=np.geomspace(.01,20,200); d=exterior(r,m,z)
        self.assertTrue(np.all(d['log_v_slope']<=-.5))
        self.assertTrue(np.all(np.diff(d['v2'])<0))
        h=1e-5; r=2.; num=(np.log(exterior(r*np.exp(h),m,z)['v2'])-np.log(exterior(r*np.exp(-h),m,z)['v2']))/(4*h)
        self.assertAlmostEqual(num,exterior(r,m,z)['log_v_slope'],places=9)

    def test_massless_limit(self):
        d=exterior(3.,[0.,0.],[.2,.3]); self.assertAlmostEqual(d['Gdyn']/d['Gpot'],1.)
        self.assertAlmostEqual(d['gamma'],1/3); self.assertAlmostEqual(d['log_v_slope'],-.5)

    def test_large_radius(self):
        m,z,*_=modes(cg=.2,ct=.3); d=exterior(100,m,z)
        self.assertAlmostEqual(d['Gdyn'],1/(8*np.pi)); self.assertAlmostEqual(d['gamma'],1.)

    def test_ball_form_factor_quadrature(self):
        R=2.; r=3.
        for m in [0.,.001,.05,.4,2.,20.]:
            e,_=kernels(r,[m],R)
            expected=np.exp(-m*r)*3/R**3*quad(lambda a:a*a*(np.sinh(m*a)/(m*a) if m*a else 1.),0,R,epsabs=1e-11)[0]
            self.assertAlmostEqual(float(e[0]),expected,places=11)
        self.assertTrue(np.isfinite(kernels(2.,[1000.],2.)[0][0]))

    def test_extended_exterior_slope(self):
        m,z,*_=modes(cg=.2,ct=.3); d=exterior(np.linspace(2,20,100),m,z,R=2.)
        self.assertTrue(np.all(d['log_v_slope']<=-.5)); self.assertTrue(np.all(np.diff(d['v2'])<0))

    def test_cassini_tolerance(self):
        eps=2.5e-5; S,q=long_range_bound(eps)
        self.assertAlmostEqual(2*S/(1+S),eps); self.assertAlmostEqual(2*q*q,S)
        self.assertAlmostEqual(1-exterior(1.,[0.],[S])['gamma'],eps)

    def test_invalid_inputs(self):
        for kw in ({'Mpl':0},{'alpha':.1},{'M':0},{'beta':float('nan')}):
            with self.assertRaises(ValueError): modes(**kw)
        for r,m,z,R in [(0,[1],[1],0),(1,[-1],[1],0),(1,[1],[-1],0),(1,[1],[1],2)]:
            with self.assertRaises(ValueError): exterior(r,m,z,R=R)

if __name__=='__main__': unittest.main(verbosity=2)
