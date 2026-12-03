import unittest
import numpy as np
import sympy as s
from ttc_cauchy import *


class CauchyTests(unittest.TestCase):
    def test_adm_inverse(self):
        rng=np.random.default_rng(9)
        for _ in range(50):
            B=rng.normal(size=(3,3)); h=B.T@B+np.eye(3); b=rng.normal(size=3); N=rng.uniform(.2,3)
            gi,hi,sh=adm(N,b,h)
            g=np.block([[np.array([[-N*N+b@h@b]]),(h@b)[None,:]],[(h@b)[:,None],h]])
            np.testing.assert_allclose(g@gi,np.eye(4),atol=1e-12)
            self.assertAlmostEqual(np.linalg.det(g),-N*N*sh*sh,places=9)

    def test_invalid_metric(self):
        for N,h in [(0,[[1]]),(1,[[-1]]),(1,[[0]]),(1,[[float('nan')]])]:
            with self.assertRaises(ValueError): adm(N,[0],h)

    def test_legendre_symbolic(self):
        N,h=s.symbols('N h',positive=True); b,v,d,p,U=s.symbols('b v d p U',real=True)
        L=s.sqrt(h)/(2*N)*(v-b*d)**2-N*s.sqrt(h)*(d*d/(2*h)+U)
        self.assertEqual(s.simplify(s.diff(L,v)-s.sqrt(h)/N*(v-b*d)),0)
        vel=N*p/s.sqrt(h)+b*d
        H=(p*v-L).subs(v,vel)
        self.assertEqual(s.simplify(H-N*(p*p/(2*s.sqrt(h))+d*d/(2*s.sqrt(h))+s.sqrt(h)*U)-b*p*d),0)

    def test_canonical_inverse_and_derivative(self):
        N,b,h=1.2,[.4,-.2],[[2,.1],[.1,1]]; d=[.5,-.3]; v=.8
        p=canonical_momentum(N,b,h,v,d)
        self.assertAlmostEqual(coordinate_velocity(N,b,h,p,d),v)
        eps=1e-6
        der=(hamiltonian(N,b,h,p+eps,d)[0]-hamiltonian(N,b,h,p-eps,d)[0])/(2*eps)
        self.assertAlmostEqual(der,v,places=8)

    def test_hamilton_equations_symbolic(self):
        t,x=s.symbols('t x'); N,h,b,u,p=[s.Function(k)(t,x) for k in ('N','h','b','u','p')]; U=s.Function('U')
        Hd=N*(p*p/(2*s.sqrt(h))+s.diff(u,x)**2/(2*s.sqrt(h))+s.sqrt(h)*U(u))+b*p*s.diff(u,x)
        self.assertEqual(s.diff(Hd,p),N*p/s.sqrt(h)+b*s.diff(u,x))
        expected=s.diff(N*s.diff(u,x)/s.sqrt(h)+b*p,x)-N*s.sqrt(h)*s.diff(U(u),u)
        self.assertEqual(s.simplify(-s.diff(Hd,u)+s.diff(s.diff(Hd,s.diff(u,x)),x)-expected),0)

    def test_shift_energy(self):
        for b in (0,.5,1):
            H,rho=hamiltonian(1,[b],[[1]],-1,[1]); self.assertGreaterEqual(H,0); self.assertEqual(rho,1)
        H,rho=hamiltonian(1,[2],[[1]],-1,[1]); self.assertEqual((H,rho),(-1,1))
        self.assertEqual(hamiltonian(1,[2],[[1]],-10,[10])[0],-100)

    def test_characteristics(self):
        N,b,h,k=1.3,[.4,-.2],[[2,.1],[.1,1]],np.array([2.,-1.]); gi,_,_=adm(N,b,h)
        for w in characteristics(N,b,h,k):
            xi=np.r_[-w,k]; self.assertAlmostEqual(xi@gi@xi,0,places=12)

    def test_symmetric_hyperbolic(self):
        rng=np.random.default_rng(19)
        for _ in range(50):
            B=rng.normal(size=(3,3)); h=B.T@B+np.eye(3); b=rng.normal(size=3); k=rng.normal(size=3); N=1.2
            A,S=principal_system(N,b,h,k)
            self.assertTrue(np.min(np.linalg.eigvalsh(S))>0)
            np.testing.assert_allclose(S@A,A.T@S,atol=1e-12)
            expected=np.r_[characteristics(N,b,h,k),-np.dot(b,k),-np.dot(b,k)]
            np.testing.assert_allclose(np.sort(-np.linalg.eigvals(A)),np.sort(expected),atol=1e-12)

    def test_shifted_massive_dispersion(self):
        for m2 in (0,.4,3):
            N,b,h,k=1.2,.3,2.,1.7
            _,w=linear_mode([0],0,k,m2,N,b,h)
            self.assertAlmostEqual((w+b*k)**2/N**2,k*k/h+m2)

    def test_exact_causal_support(self):
        x=np.linspace(-6,6,2401); N,b,h,t=1.2,.4,2.,2.
        c=N/np.sqrt(h); u=exact_massless(x,t,N,b,h)
        outside=(x<-1-b*t-c*t)|(x>1-b*t+c*t)
        self.assertEqual(np.max(np.abs(u[outside])),0)
        self.assertGreater(np.max(u),0)

    def test_discrete_exact_cfl_one(self):
        dx=.05; x=dx*np.arange(-120,120); u=bump(x); steps=40
        got=leapfrog_massless(u,dx,dx,steps)
        np.testing.assert_allclose(got,exact_massless(x,steps*dx),atol=1e-13)
        with self.assertRaises(ValueError): leapfrog_massless(u,dx,1.1*dx,steps)

    def test_wave_convergence(self):
        errors=[]
        for n in (80,160,320):
            dx=2*np.pi/n; dt=dx/2; steps=n//4; x=np.arange(n)*dx
            got=leapfrog_massless(np.cos(3*x),dx,dt,steps)
            expected=np.cos(3*x)*np.cos(3*steps*dt)
            errors.append(float(np.max(np.abs(got-expected))))
        self.assertTrue(all(3.8<a/b<4.2 for a,b in zip(errors,errors[1:])),errors)


if __name__=='__main__': unittest.main(verbosity=2)
