import unittest
import numpy as np
import sympy as s
from scipy.integrate import quad
from ttc_selfgrav import *


class SelfGravityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sol=solve_ground()
        cls.d=diagnostics(cls.sol)

    def test_vacuum_spherical_rhs(self):
        np.testing.assert_array_equal(spherical_rhs(2,[0,0,1,0,0,0],0),0)

    def test_schwarzschild_exterior(self):
        r,G,M=3.,.1,2.; f=1-2*G*M/r
        rhs=spherical_rhs(r,[M,np.log(f)/2,1,0,0,0],0,G=G)
        np.testing.assert_allclose(rhs,[0,G*M/(r*r*f),0,0,0,0])

    def test_static_active_source(self):
        rho,pr,pt=spherical_stress(.7,.2,-.3,.1,0,-.1,.8)
        self.assertAlmostEqual(rho+pr+2*pt,-2*potential(.7,.1))

    def test_rotating_asymptotic_obstruction(self):
        for omega in (.01,.5,2):
            rho,pr,pt=spherical_stress(1,0,0,0,omega,0,1)
            self.assertAlmostEqual(rho,omega**2/2)
            self.assertGreater(rho,0)
        self.assertGreater(potential(0,.5),0)

    def test_regular_centre(self):
        p,dp,V,dV=self.sol.sol(0)
        self.assertAlmostEqual(p,1.)
        self.assertAlmostEqual(dp,0.)
        self.assertAlmostEqual(dV,0.)
        np.testing.assert_allclose(self.sol.sol(0,1)[[1,3]], [2*(V-self.sol.p[0])*p/3,p*p/3],atol=1e-7)

    def test_outer_matching(self):
        R=self.sol.x[-1]; p,dp,V,dV=self.sol.sol(R)
        self.assertLess(abs(p),1e-12)
        self.assertLess(abs(dV+V/R),1e-12)

    def test_nodeless_and_binding(self):
        r=np.linspace(0,self.sol.x[-1],3001); p,dp,V,dV=self.sol.sol(r)
        self.assertGreaterEqual(p.min(),-1e-10)
        self.assertLess(self.d['mu'],0)
        self.assertLess(self.d['energy'],0)
        self.assertTrue(np.all(np.diff(p)<=1e-10))

    def test_residual(self):
        r=np.linspace(.01,29.9,3000); y=self.sol.sol(r); dy=self.sol.sol(r,1)
        eq=np.array([y[1],2*(y[2]-self.sol.p[0])*y[0]-2*y[1]/r,y[3],y[0]**2-2*y[3]/r])
        self.assertLess(np.max(np.abs(dy-eq)),2e-7)

    def test_mass_conservation_poisson(self):
        self.assertAlmostEqual(self.d['mass'],self.d['density_mass'],places=8)
        r=np.linspace(0,30,1000); _,V,M,v2=profile(self.sol,r)
        self.assertTrue(np.all(np.diff(M)>=-1e-9))

    def test_virial_eigenvalue_balance(self):
        self.assertLess(abs(self.d['virial']),1e-7)
        self.assertLess(abs(self.d['eigen_balance']),1e-7)

    def test_fixed_mass_dilation(self):
        K,W=self.d['kinetic'],self.d['binding']; E=dilation_energy(K,W,1.)
        for a in (.5,.9,1.1,2.): self.assertGreater(dilation_energy(K,W,a),E)
        self.assertGreater(2*K,0.)

    def test_scaling_symmetry_symbolic(self):
        r,a=s.symbols('r a',positive=True); x=s.Symbol('x',positive=True)
        p=s.Function('p'); V=s.Function('V'); mu=s.Symbol('mu')
        lap=lambda f:s.diff(f,r,2)+2*s.diff(f,r)/r
        orig1=s.diff(p(x),x,2)+2*s.diff(p(x),x)/x-2*(V(x)-mu)*p(x)
        orig2=s.diff(V(x),x,2)+2*s.diff(V(x),x)/x-p(x)**2
        pp=a*a*p(a*r); VV=a*a*V(a*r)
        self.assertEqual(s.simplify(lap(pp)-2*(VV-a*a*mu)*pp-a**4*orig1.subs(x,a*r)),0)
        self.assertEqual(s.simplify(lap(VV)-pp**2-a**4*orig2.subs(x,a*r)),0)

    def test_scaled_observables(self):
        p,V,M,v2=profile(self.sol,2.); a=.1
        np.testing.assert_allclose(profile(self.sol,2/a,a),[a*a*p,a*a*V,a*M,a*a*v2])
        self.assertAlmostEqual(projected_mass(self.sol,2/a,a),a*projected_mass(self.sol,2),places=10)

    def test_lensing_projection(self):
        for b in (.5,2,4):
            _,_,M,_=profile(self.sol,b); P=projected_mass(self.sol,b)
            self.assertGreater(P,M); self.assertLess(P,self.d['mass'])
            # Independently integrate the potential gradient along the light path.
            def integrand(th):
                c=np.cos(th); return float(profile(self.sol,b/c)[2])*c
            inferred=quad(integrand,0,np.pi/2,epsabs=1e-9)[0]
            self.assertAlmostEqual(P,inferred,places=7)

    def test_refinement_and_kepler_tail(self):
        other=solve_ground(R=24,nodes=300,tol=1e-7)
        r=np.linspace(0,12,300)
        np.testing.assert_allclose(other.sol(r),self.sol.sol(r),atol=3e-7)
        self.assertAlmostEqual(other.p[0],self.sol.p[0],places=6)
        _,_,M,v2=profile(self.sol,60)
        self.assertAlmostEqual(M,self.d['mass']); self.assertAlmostEqual(v2,M/60)

    def test_weak_field_scaling(self):
        a=.01; p,V,M,v2=profile(self.sol,self.d['peak_radius']/a,a)
        self.assertLess(abs(V),1e-3); self.assertLess(v2,1e-3)
        self.assertAlmostEqual(np.sqrt(v2),a*self.d['peak_velocity'])


if __name__=='__main__': unittest.main(verbosity=2)
