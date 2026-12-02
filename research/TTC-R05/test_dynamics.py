import unittest
import numpy as np
import sympy as s
from ttc_dynamics import *


def state(n=32):
    x=2*np.pi*np.arange(n)/n
    u=np.column_stack((1+.12*np.cos(x),.07*np.sin(2*x),.08*np.cos(3*x)))
    p=np.column_stack((.04*np.sin(x),.11+.03*np.cos(x),.02*np.sin(2*x)))
    return u,p,2*np.pi/n


class DynamicsTests(unittest.TestCase):
    def test_symbolic_gradient(self):
        x,y,t,a,b,l,v,w=s.symbols('x y t a b l v w',real=True)
        d=x*x+y*y-v*v; z=t-w
        U=a*d*d/4+b*z*z/2+l*z*d
        self.assertEqual(s.simplify(s.Matrix([s.diff(U,i) for i in (x,y,t)])-s.Matrix([x*(a*d+2*l*z),y*(a*d+2*l*z),b*z+l*d])),s.zeros(3,1))

    def test_gradient_finite_difference(self):
        m=Model(); u,p,dx=state(12); eps=1e-6
        for j in range(3):
            du=np.zeros_like(u); du[:,j]=eps
            np.testing.assert_allclose((m.potential(u+du)-m.potential(u-du))/(2*eps),m.gradient(u)[:,j],atol=1e-9)

    def test_lattice_energy_gradient(self):
        m=Model(); u,p,dx=state(12); rng=np.random.default_rng(5); d=rng.normal(size=u.shape); eps=1e-6
        derivative=(energy(u+eps*d,p,dx,m)-energy(u-eps*d,p,dx,m))/(2*eps)
        self.assertAlmostEqual(derivative,-dx*np.sum(acceleration(u,dx,m)*d),places=8)

    def test_stationary_vacuum(self):
        m=Model(); u=np.tile([m.v,0,m.w],(16,1)); p=np.zeros_like(u)
        v,q,e,c=simulate(u,p,.2,.01,100,m)
        np.testing.assert_array_equal(v,u); np.testing.assert_array_equal(q,p)
        np.testing.assert_array_equal(e,0)

    def test_positive_energy(self):
        m=Model(); rng=np.random.default_rng(42); u=rng.normal(size=(1000,3))
        m.require_stable(); self.assertTrue(np.all(m.potential(u)>=-1e-14))
        with self.assertRaises(ValueError): Model(alpha=0).require_stable()
        with self.assertRaises(ValueError): Model(beta=0).require_stable()

    def test_spatial_second_order(self):
        errs=[]
        for n in (32,64,128):
            x=2*np.pi*np.arange(n)/n; u=np.sin(3*x)
            errs.append(np.max(np.abs(laplacian(u,2*np.pi/n)+9*u)))
        self.assertTrue(all(3.8<a/b<4.2 for a,b in zip(errs,errs[1:])))

    def test_time_second_order(self):
        m=Model(); u,p,dx=state(); dt=.04; end=1.6
        ref=simulate(u,p,dx,dt/32,round(end/(dt/32)),m)[0]
        errs=[]
        for h in (dt,dt/2,dt/4):
            errs.append(np.linalg.norm(simulate(u,p,dx,h,round(end/h),m)[0]-ref))
        self.assertTrue(all(3.8<a/b<4.2 for a,b in zip(errs,errs[1:])))

    def test_energy_and_charge(self):
        m=Model(); u,p,dx=state(); _,_,e,q=simulate(u,p,dx,.01,2000,m)
        self.assertLess(np.max(np.abs(e-e[0]))/e[0],.001)
        self.assertLess(np.max(np.abs(q-q[0])),1e-12)

    def test_verlet_reversible(self):
        m=Model(); u,p,dx=state(); a,b,_,_=simulate(u,p,dx,.015,100,m)
        for _ in range(100): a,b=verlet(a,b,dx,-.015,m)
        np.testing.assert_allclose(a,u,atol=1e-12); np.testing.assert_allclose(b,p,atol=1e-12)

    def test_free_tension_wave(self):
        m=Model(coupling=0,beta=2); n=64; dx=2*np.pi/n; x=dx*np.arange(n)
        u=np.column_stack((np.ones(n),np.zeros(n),.1*np.cos(2*x))); p=np.zeros_like(u)
        t=2; dt=.005; v,_,_,_=simulate(u,p,dx,dt,round(t/dt),m)
        omega=np.sqrt(2+4*np.sin(dx)**2/dx**2)
        np.testing.assert_allclose(v[:,2],u[:,2]*np.cos(omega*t),atol=5e-6)

    def test_tachyon_growth_at_symmetric_saddle(self):
        m=Model(); n=16; mu=np.sqrt(m.A)*m.v; amp=1e-7
        u=np.tile([amp,0,m.w+m.coupling*m.v**2/m.beta],(n,1)); p=np.tile([mu*amp,0,0],(n,1))
        v,_,_,_=simulate(u,p,.2,.005,400,m)
        self.assertAlmostEqual(v[0,0]/amp,np.exp(2*mu),places=4)

    def test_rotating_relative_equilibrium(self):
        m=Model(); omega=.2; r=np.sqrt(m.v*m.v+omega**2/m.A); t0=m.w-m.coupling*(r*r-m.v*m.v)/m.beta
        u=np.tile([r,0,t0],(16,1)); p=np.tile([0,omega*r,0],(16,1)); t=3
        v,_,_,_=simulate(u,p,.2,.01,300,m)
        expected=np.tile([r*np.cos(omega*t),r*np.sin(omega*t),t0],(16,1))
        np.testing.assert_allclose(v,expected,atol=1e-5)

    def test_linear_cfl(self):
        dx=.2; m2=3.; bound=linear_step_limit(dx,m2); omega=np.sqrt(4/dx**2+m2)
        self.assertAlmostEqual(bound*omega,2)
        for factor in (.9,1.1):
            h=bound*factor; a=1-h*h*omega*omega/2
            matrix=np.array([[a,h],[-h*omega*omega*(1-h*h*omega*omega/4),a]])
            radius=np.max(np.abs(np.linalg.eigvals(matrix)))
            if factor<1: self.assertAlmostEqual(radius,1)
            else: self.assertGreater(radius,1)

    def test_graph_gradient(self):
        m=Model(); u,_,_=state(8); edges=[(i,(i+1)%8,1+.1*i) for i in range(8)]; rng=np.random.default_rng(6); d=rng.normal(size=u.shape); eps=1e-6
        e,g=graph_energy_grad(u,edges,m)
        derivative=(graph_energy_grad(u+eps*d,edges,m)[0]-graph_energy_grad(u-eps*d,edges,m)[0])/(2*eps)
        self.assertAlmostEqual(derivative,np.sum(g*d),places=8)
        with self.assertRaises(ValueError): graph_energy_grad(u,[(0,1,-1)],m)

    def test_relaxation(self):
        m=Model(); u,_,_=state(16); edges=[(i,(i+1)%16,1.) for i in range(16)]
        v,e,res,ok=relax(u,edges,m,step=1.,tol=1e-7)
        self.assertTrue(ok); self.assertLessEqual(res,1e-7)
        self.assertTrue(np.all(np.diff(e)<=1e-14)); self.assertLess(e[-1],1e-12)
        np.testing.assert_allclose(np.linalg.norm(v[:,:2],axis=1),1,atol=1e-6)

    def test_stationary_saddle_not_global_minimum(self):
        m=Model(); u=np.tile([0.,0.,m.w+m.coupling*m.v**2/m.beta],(8,1))
        v,e,res,ok=relax(u,[],m)
        self.assertTrue(ok); self.assertEqual(res,0); self.assertGreater(e[-1],0)


if __name__=='__main__': unittest.main(verbosity=2)
