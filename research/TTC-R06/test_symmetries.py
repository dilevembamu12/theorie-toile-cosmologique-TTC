import itertools
import pathlib
import sys
import unittest
import numpy as np
import sympy as s
from ttc_symmetries import *

# R05 is an explicit cross-stage dependency (sibling folder in the repository).
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R05'))
from ttc_dynamics import Model, acceleration, graph_energy_grad, verlet


class SymmetryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.coords=s.symbols('t x', real=True)
        cls.scalar=scalar_model(cls.coords)
        cls.gauge=gauge_model(cls.coords)

    def assertZero(self, expr):
        if isinstance(expr,s.MatrixBase):
            self.assertEqual(expr.applyfunc(s.simplify),s.zeros(*expr.shape))
        else:
            self.assertEqual(s.simplify(expr),0)

    def test_lorentz_kinetic(self):
        # Exact boost with velocity 3/5; nontrivial spatial rotation too.
        B=s.eye(4); B[0,0]=B[1,1]=s.Rational(5,4); B[0,1]=B[1,0]=s.Rational(-3,4)
        R=s.eye(4); R[1,1]=R[2,2]=0; R[1,2]=-1; R[2,1]=1
        L=R*B; eta=metric(4)
        self.assertEqual(L.T*eta*L,eta); self.assertEqual(L.det(),1)
        z=s.Matrix(s.symbols('z0:4')); self.assertZero((z.T*L.T*eta*L*z-z.T*eta*z)[0])

    def test_global_phase_potential(self):
        (X,Y,T),U,*_=self.scalar
        self.assertZero(-Y*s.diff(U,X)+X*s.diff(U,Y))
        self.assertZero(U.subs(Y,-Y)-U)

    def test_scalar_euler_derivatives(self):
        u,U,L,E,*_=self.scalar
        self.assertZero(s.Matrix([euler(L,f,self.coords) for f in u])-E)

    def test_global_noether_off_shell(self):
        (X,Y,T),U,L,E,j,_=self.scalar
        self.assertZero(div(j,self.coords)-Y*E[0]+X*E[1])
        self.assertZero(j[0]-X*s.diff(Y,self.coords[0])+Y*s.diff(X,self.coords[0]))

    def test_stress_divergence(self):
        u,U,L,E,j,H=self.scalar; eta=metric(2)
        self.assertEqual(H,H.T)
        for nu in range(2):
            self.assertZero(div(H[:,nu],self.coords)-sum(E[i]*(eta*grad(f,self.coords))[nu] for i,f in enumerate(u)))
        self.assertZero(H[0,0]-sum(s.diff(f,c)**2 for f in u for c in self.coords)/2-U)

    def test_poincare_angular_current(self):
        u,U,L,E,j,H=self.scalar; raised=s.Matrix(self.coords)  # coordinates already contravariant
        M=raised[0]*H[:,1]-raised[1]*H[:,0]
        self.assertZero(div(M,self.coords)-raised[0]*div(H[:,1],self.coords)+raised[1]*div(H[:,0],self.coords))

    def test_gauge_covariance(self):
        r,phi,A,g,C,F,*_=self.gauge; chi=s.Function('chi')(*self.coords)
        Ap=A+grad(chi,self.coords)/g
        self.assertZero(grad(phi+chi,self.coords)-g*Ap-C)
        Fp=s.Matrix(2,2,lambda i,j:s.diff(Ap[j],self.coords[i])-s.diff(Ap[i],self.coords[j]))
        self.assertZero(Fp-F)
        # Without a connection a local phase shift changes the kinetic term.
        self.assertNotEqual(s.expand((grad(phi+chi,self.coords).T*metric(2)*grad(phi+chi,self.coords)-grad(phi,self.coords).T*metric(2)*grad(phi,self.coords))[0]),0)

    def test_gauge_euler_sign(self):
        r,phi,A,g,C,F,L,j,Ephi,EA=self.gauge
        self.assertZero(euler(L,phi,self.coords)-Ephi)
        self.assertZero(s.Matrix([euler(L,a,self.coords) for a in A])-EA)

    def test_second_noether_identity(self):
        *_,g,C,F,L,j,Ephi,EA=self.gauge
        self.assertZero(Ephi-div(EA,self.coords)/g)

    def test_bianchi_4d(self):
        coords=s.symbols('t x y z'); A=[s.Function('B'+str(i))(*coords) for i in range(4)]
        F=s.Matrix(4,4,lambda i,j:s.diff(A[j],coords[i])-s.diff(A[i],coords[j]))
        for i,j,k in itertools.combinations(range(4),3):
            self.assertZero(s.diff(F[j,k],coords[i])+s.diff(F[k,i],coords[j])+s.diff(F[i,j],coords[k]))

    def test_vector_mass(self):
        r,phi,A,g,C,F,L,j,Ephi,EA=self.gauge
        p=s.Symbol('p',positive=True); Z=s.Symbol('Z',positive=True)
        sub={r:p,phi:0}; eta=metric(2)
        massive=EA.subs(sub).doit(); free=s.Matrix([sum(s.diff((eta*F*eta)[i,k],self.coords[i]) for i in range(2)) for k in range(2)])
        self.assertZero(massive-free+g*g*p*p*eta*A)
        # Canonical normalization for -Z F^2/4 gives m^2=g^2 p^2/Z.
        Ac=s.Matrix(s.symbols('Ac0:2')); term=-g*g*p*p*(Ac.T*eta*Ac)[0]/(2*Z)
        self.assertZero(s.hessian(term,list(Ac))+g*g*p*p*eta/Z)

    def test_lattice_local_charge(self):
        rng=np.random.default_rng(62); u=rng.normal(size=(24,3)); dx=.2
        a=acceleration(u,dx,Model()); X,Y=u[:,0],u[:,1]
        rho_dot=X*a[:,1]-Y*a[:,0]
        j=(Y*np.roll(X,-1)-X*np.roll(Y,-1))/dx
        np.testing.assert_allclose(rho_dot+(j-np.roll(j,1))/dx,0,atol=1e-12)

    def test_r05_rotation_equivariance(self):
        rng=np.random.default_rng(82); u=rng.normal(size=(12,3)); p=rng.normal(size=u.shape)
        c,d=np.cos(.7),np.sin(.7); R=np.array([[c,-d,0],[d,c,0],[0,0,1]])
        a,b=verlet(u,p,.3,.01,Model()); ar,br=verlet(u@R.T,p@R.T,.3,.01,Model())
        np.testing.assert_allclose(ar,a@R.T,atol=1e-12); np.testing.assert_allclose(br,b@R.T,atol=1e-12)

    def test_graph_symmetry_and_permutation(self):
        rng=np.random.default_rng(92); u=rng.normal(size=(8,3)); edges=[(i,(i+1)%8,.5+i) for i in range(8)]
        E,g=graph_energy_grad(u,edges,Model()); tangent=np.column_stack((-u[:,1],u[:,0],np.zeros(8)))
        self.assertAlmostEqual(np.sum(g*tangent),0,places=11)
        perm=rng.permutation(8); inv=np.argsort(perm)
        e,h=graph_energy_grad(u[perm],[(inv[i],inv[j],w) for i,j,w in edges],Model())
        self.assertAlmostEqual(e,E,places=11); np.testing.assert_allclose(h,g[perm],atol=1e-12)

    def test_graph_local_gauge_and_holonomy(self):
        psi=np.array([1+2j,.2-1j,2+.5j]); edges=[(0,1,.5,.1),(1,2,1.,.2),(2,0,2.,.3)]; chi=np.array([.7,-1.,.4])
        p,e=transform_links(psi,edges,chi)
        self.assertAlmostEqual(link_energy(psi,edges),link_energy(p,e),places=12)
        self.assertAlmostEqual(abs(np.exp(1j*sum(q[3] for q in edges))-np.exp(1j*sum(q[3] for q in e))),0,places=12)
        self.assertNotAlmostEqual(link_energy(psi,edges),link_energy(p,edges))
        self.assertAlmostEqual(link_energy(psi,edges),link_energy(psi,[(j,i,w,-z) for i,j,w,z in edges]),places=12)


if __name__=='__main__': unittest.main(verbosity=2)
