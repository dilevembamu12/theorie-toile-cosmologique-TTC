import unittest
import numpy as np
import sympy as s
from ttc_radial import *


class RadialTests(unittest.TestCase):
    def test_exact_inverse_radius_obstruction(self):
        r,B,C,a,b,l,v,h,d=s.symbols('r B C a b l v h d',nonzero=True,real=True)
        g=B/r; phase=C/B**2
        tau=(a*v*v-phase**2-2*d-a*g*g)/(2*l)
        lap=lambda f:s.diff(f,r,2)+2*s.diff(f,r)/r
        self.assertEqual(s.simplify(lap(g)-g*phase**2-g*(a*(g*g-v*v)+2*l*tau+2*d)),0)
        residual=s.expand(lap(tau)-b*tau-l*(g*g-h))
        self.assertEqual(s.simplify(residual.coeff(r,-4)+a*B*B/l),0)
        self.assertEqual(s.simplify(s.expand(a*(g*g-v*v)+phase**2+2*d).coeff(r,-2)-a*B*B),0)

    def test_current_flux_and_phase_energy(self):
        r,B,C=s.symbols('r B C',positive=True); g=B/r; phip=C/B**2
        self.assertEqual(s.simplify(r*r*g*g*phip),C)
        self.assertEqual(s.simplify(r*r*g*g*phip**2/2),C*C/(2*B*B))

    def test_asymptotic_energy_lower_bound(self):
        m=Model(); r=np.array([2.,10.,100.,1e5]); g=1/r; tau=-m.lam*(g*g-m.v*m.v)/m.beta
        np.testing.assert_allclose(m.potential(g,tau),m.A*(g*g-m.v*m.v)**2/4)
        self.assertGreater(m.potential(g[-1],tau[-1]),.24)

    def test_yukawa(self):
        r,m=s.symbols('r m',positive=True); f=s.exp(-m*r)/r
        self.assertEqual(s.simplify(s.diff(f,r,2)+2*s.diff(f,r)/r-m*m*f),0)
        self.assertEqual(s.simplify(s.diff(f,r)+(m+1/r)*f),0)

    def test_model_domain(self):
        for kw in [dict(beta=0),dict(alpha=.5),dict(v=0),dict(lam=float('nan'))]:
            with self.assertRaises(ValueError): Model(**kw)
        m=Model(); M=m.mass_matrix(); np.testing.assert_allclose(M@M,m.hessian(),atol=1e-12)

    def test_vacuum_bvp(self):
        m=Model(); z=lambda r:np.zeros_like(r); sol=solve_radial(m,z)
        np.testing.assert_allclose(sol.y,0,atol=1e-14)
        self.assertEqual(diagnostics(sol,m,z)['gradient_energy'],0)

    def test_manufactured_decoupled_source(self):
        m=Model(lam=0); j=lambda r:(m.beta+6-4*r*r)*np.exp(-r*r)
        sol=solve_radial(m,j,R=9,tol=1e-9)
        r=np.linspace(0,9,500); y=sol.sol(r)
        np.testing.assert_allclose(y[0],0,atol=1e-11)
        np.testing.assert_allclose(y[1],np.exp(-r*r),atol=3e-9)

    def test_regular_centre_and_robin(self):
        m=Model(); sol=solve_radial(m); R=sol.x[-1]
        np.testing.assert_allclose(sol.sol(0)[2:],0,atol=1e-12)
        np.testing.assert_allclose(sol.sol(R)[2:]+(m.mass_matrix()+np.eye(2)/R)@sol.sol(R)[:2],0,atol=1e-12)
        c=sol.sol(0); f=m.force(m.v+c[0],c[1]); f[1]-=compact_source(0.)
        np.testing.assert_allclose(sol.sol(0,1)[2:],f/3,atol=2e-7)

    def test_nonlinear_response(self):
        m=Model(); sol=solve_radial(m); d=diagnostics(sol,m,compact_source)
        self.assertLess(d['center_gamma'],m.v); self.assertGreater(d['center_gamma'],0)
        self.assertGreater(d['center_tau'],0); self.assertLess(d['max_residual'],2e-7)
        self.assertLess(d['outer_delta'],1e-5)

    def test_weak_source_linearization(self):
        m=Model(); r=np.linspace(0,8,401); errors=[]
        for J in (.02,.01,.005):
            j=lambda r:compact_source(r,J)
            a=solve_radial(m,j).sol(r)[:2]; b=solve_radial(m,j,linear=True).sol(r)[:2]
            errors.append(np.max(np.abs(a-b)))
        self.assertTrue(all(3.8<x/y<4.2 for x,y in zip(errors,errors[1:])),errors)

    def test_domain_refinement(self):
        m=Model(); r=np.linspace(0,6,301)
        a=solve_radial(m,R=12).sol(r); b=solve_radial(m,R=20).sol(r)
        self.assertLess(np.max(np.abs(a-b)),2e-7)

    def test_sourced_virial(self):
        m=Model(); sol=solve_radial(m,R=24); d=diagnostics(sol,m,compact_source)
        self.assertGreater(d['gradient_energy']+3*d['potential_energy'],0)
        self.assertLess(abs(d['virial']),1e-7)


if __name__=='__main__': unittest.main(verbosity=2)
