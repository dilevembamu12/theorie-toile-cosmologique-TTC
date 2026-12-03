import unittest
import numpy as np
import sympy as s
from ttc_gravity import *


class GravityTests(unittest.TestCase):
    def test_matter_metric_variation(self):
        a,b,c,d=s.symbols('a b c d', positive=True)
        p,q,r,z,U=s.symbols('p q r z U', real=True)
        x=[a,b,c,d]; inv=s.diag(-a,b,c,d); g=inv.inv(); grad=s.Matrix([p,q,r,z]); vol=1/s.sqrt(a*b*c*d)
        L=-(grad.T*inv*grad)[0]/2-U
        T=grad*grad.T+g*L
        for i,v in enumerate(x):
            sign=-1 if i==0 else 1
            self.assertEqual(s.simplify(-2*s.diff(vol*L,v)/(vol*sign)-T[i,i]),0)

    def test_flrw_curvature(self):
        t,x,y,z=s.symbols('t x y z'); a=s.Function('a',positive=True)(t); h=s.diff(a,t)/a
        _,R,G=einstein_tensor((t,x,y,z),s.diag(-1,a*a,a*a,a*a))
        self.assertEqual(s.simplify(R-6*(s.diff(h,t)+2*h*h)),0)
        self.assertEqual(s.simplify(G[0,0]-3*h*h),0)
        for i in (1,2,3): self.assertEqual(s.simplify(G[i,i]/a**2+2*s.diff(h,t)+3*h*h),0)

    def test_trace_not_einstein(self):
        t=s.Symbol('t',positive=True); x,y,z=s.symbols('x y z'); _,R,G=einstein_tensor((t,x,y,z),s.diag(-1,t,t,t))
        self.assertEqual(R,0)
        self.assertEqual(s.simplify(G[0,0]-3/(4*t*t)),0)

    def test_minisuperspace_variations(self):
        t=s.Symbol('t'); a,N=s.Function('a',positive=True)(t),s.Function('N',positive=True)(t); u=s.Function('u')(t); M2,Lam=s.symbols('M2 Lambda',positive=True); U=s.Function('U')(u)
        H=s.diff(a,t)/(N*a); K=s.diff(u,t)**2/(2*N*N); W=U+M2*Lam
        L=-3*M2*a*s.diff(a,t)**2/N+a**3*s.diff(u,t)**2/(2*N)-N*a**3*W
        self.assertEqual(s.simplify(s.diff(L,N)/a**3-(3*M2*H**2-K-W)),0)
        EL=lambda f:s.diff(L,f)-s.diff(s.diff(L,s.diff(f,t)),t)
        self.assertEqual(s.simplify(EL(a)/(3*N*a*a)-(M2*(2*s.diff(H,t)/N+3*H*H)+K-W)),0)
        self.assertEqual(s.simplify(EL(u)/(-N*a**3)-(s.diff(s.diff(u,t)/N,t)/N+3*H*s.diff(u,t)/N+s.diff(U,u))),0)

    def test_constraint_identity(self):
        t=s.Symbol('t'); M2,Lam=s.symbols('M2 Lambda'); H=s.Function('H')(t); u=[s.Function(x)(t) for x in ('X','Y','T')]; U=s.Function('U')(*u)
        K=sum(s.diff(f,t)**2 for f in u)/2; C=3*M2*H**2-M2*Lam-K-U
        E=[s.diff(f,t,2)+3*H*s.diff(f,t)+s.diff(U,f) for f in u]
        self.assertEqual(s.simplify(s.diff(C,t)-6*M2*H*(s.diff(H,t)+K/M2)+sum(s.diff(f,t)*e for f,e in zip(u,E))),0)

    def test_adm_hamiltonian_constraint(self):
        H,M2,rho,Lam=s.symbols('H M2 rho Lambda'); h=s.diag(2,3,4); K=-H*h; mixed=h.inv()*K
        self.assertEqual(s.expand(s.trace(mixed)**2-s.trace(mixed*mixed)-2*(Lam+rho/M2)-2*(3*H*H-Lam-rho/M2)),0)

    def test_minkowski_vacuum(self):
        r=flrw(Model(),[1,0,0],[0,0,0]); np.testing.assert_array_equal(r['a'],1); np.testing.assert_array_equal(r['H'],0); np.testing.assert_array_equal(r['rho'],0)

    def test_de_sitter_vacuum(self):
        r=flrw(Model(Lambda=.12),[1,0,0],[0,0,0],end=3)
        np.testing.assert_allclose(r['a'],np.exp(.2*r['t']),rtol=1e-12); np.testing.assert_allclose(r['C'],0,atol=1e-14)

    def test_saddle_de_sitter_and_instability(self):
        m=Model(); r=flrw(m,[0,0,.5],[0,0,0],end=10)
        np.testing.assert_allclose(r['H'],np.sqrt(.25/3),rtol=1e-12)
        p=flrw(m,[.001,0,.5],[0,0,0],end=10)
        self.assertGreater(p['u'][0,-1],.1); self.assertLess(p['rho'][-1],p['rho'][0])

    def test_dynamic_constraint_and_charge(self):
        for branch,end in [(1,10),(-1,1)]:
            r=flrw(Model(),[1.1,.1,.08],[.02,.2,-.03],branch=branch,end=end)
            self.assertLess(np.max(np.abs(r['C'])),2e-10)
            self.assertLess(np.max(np.abs(r['Q']-r['Q'][0])),2e-9)
            self.assertTrue(np.all(np.diff(r['H'])<=1e-12))
            self.assertEqual(r['a'][-1]>1,branch==1)

    def test_numerical_refinement(self):
        args=(Model(),[1.1,.1,.08],[.02,.2,-.03]); ref=flrw(*args,rtol=1e-12,atol=1e-14)
        coarse=flrw(*args,rtol=1e-5,atol=1e-7); fine=flrw(*args,rtol=1e-8,atol=1e-10)
        ec=np.max(np.abs(coarse['u']-ref['u'])); ef=np.max(np.abs(fine['u']-ref['u']))
        self.assertLess(ef,ec/10)

    def test_invalid_parameters_and_constraint(self):
        for kw in ({'Mpl':0},{'beta':0},{'alpha':.1}):
            with self.assertRaises(ValueError): Model(**kw)
        with self.assertRaises(ValueError): flrw(Model(Lambda=-1),[1,0,0],[0,0,0])

    def test_frame_metric_positive(self):
        rng=np.random.default_rng(14)
        for _ in range(100):
            F=np.exp(rng.uniform(-3,3)); d=rng.normal(size=3); K=frame_metric(F,d,2)
            self.assertGreaterEqual(np.min(np.linalg.eigvalsh(K)),4/F-1e-10)
        with self.assertRaises(ValueError): frame_metric(0,[1,0,0],1)

    def test_frame_minisuperspace(self):
        a,N,F,m=s.symbols('a N F m',positive=True); adot,Fdot,W,p2=s.symbols('adot Fdot W p2',real=True)
        omega=s.sqrt(F)/m; aE=omega*a; NE=omega*N; daE=omega*adot+a*omega*Fdot/(2*F)
        KE=m*m*p2/F+s.Rational(3,2)*m*m*Fdot**2/F**2
        LE=-3*m*m*aE*daE**2/NE+aE**3*KE/(2*NE)-NE*aE**3*m**4*W/F**2
        LJ=-3*F*a*adot**2/N-3*a*a*adot*Fdot/N+a**3*p2/(2*N)-N*a**3*W
        self.assertEqual(s.simplify(LE-LJ),0)

    def test_frame_masses_and_coupling(self):
        H=Model().hessian_vacuum(); K=frame_metric(1,[.4,0,.6],1); m2=effective_masses(H,K)
        self.assertAlmostEqual(m2[0],0,places=12); self.assertGreater(m2[1],0)
        np.testing.assert_allclose(effective_masses(H,np.eye(3)),np.linalg.eigvalsh(H))
        np.testing.assert_allclose(frame_matter_coupling([0,0,0],1,[.4,0,.6]),[-.2,0,-.3])

if __name__=='__main__': unittest.main(verbosity=2)
