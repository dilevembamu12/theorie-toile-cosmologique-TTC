import pathlib,sys,unittest
import numpy as np
import sympy as s
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_perturbations import hessian,operators,tangent_rhs,rotating_rhs,residual,omega_squared

class Perturbations(unittest.TestCase):
    def setUp(self):
        self.rng=np.random.default_rng(23)
        self.box=Box(8,20.,.2)
        self.phi=self.rng.uniform(.2,1,(8,8,8))
        self.a,self.b=self.rng.normal(size=(2,8,8,8))
    def test_symbolic_hessian(self):
        x,y,t=s.symbols('x y t')
        D=x*x+y*y-4
        U=3*D**2/4+5*(t-1)**2/2+2*(t-1)*D
        expected=s.lambdify((x,y,t),s.hessian(U,(x,y,t)),'numpy')
        for u in [(0,0,0),(2,0,1),(.3,-.7,2)]:
            np.testing.assert_allclose(hessian(u,3,5,2,2,1),expected(*u))
    def test_vacuum(self):
        vals=np.linalg.eigvalsh(hessian((2,0,1),3,5,2,2,1))
        self.assertAlmostEqual(vals[0],0)
        self.assertGreater(vals[1],0)
    def test_finite_difference(self):
        for gravity in (True,False):
            box=Box(8,20.,-.2,gravity)
            p=self.phi; z=self.a+1j*self.b; e=1e-5
            fd=(rotating_rhs(box,p+e*z,.3)-rotating_rhs(box,p-e*z,.3))/(2*e)
            np.testing.assert_allclose(fd,tangent_rhs(box,p,.3,self.a,self.b),rtol=2e-7,atol=2e-8)
    def test_self_adjoint(self):
        p,a,b=self.phi,self.a,self.b
        la,ma=operators(self.box,p,.2,a,a)
        lb,mb=operators(self.box,p,.2,b,b)
        self.assertAlmostEqual(np.vdot(a,lb),np.vdot(la,b),places=9)
        self.assertAlmostEqual(np.vdot(a,mb),np.vdot(ma,b),places=9)
    def test_uniform_phase(self):
        p=np.ones((8,8,8))
        np.testing.assert_allclose(residual(self.box,p,.2),0,atol=1e-12)
        np.testing.assert_allclose(tangent_rhs(self.box,p,.2,p*0,p),0,atol=1e-12)
    def test_uniform_dispersion(self):
        for gravity in (True,False):
            for eta in (-.2,0,1):
                box=Box(8,20.,eta,gravity)
                p=np.ones((8,8,8))*1.3
                for mode in (1,2,3):
                    a=np.broadcast_to(np.cos(2*np.pi*mode*np.arange(8)/8)[:,None,None],p.shape)
                    k2=(2*np.pi*mode/20)**2
                    lp,lm=operators(box,p,eta*1.3**2,a,a)
                    np.testing.assert_allclose(lm,k2*a/2,atol=1e-10)
                    np.testing.assert_allclose(lp*k2/2,omega_squared(k2,1.3,eta,gravity)*a,atol=1e-10)
    def test_mass_tangent(self):
        p=np.ones((8,8,8))
        a=self.a-self.a.mean()
        self.assertAlmostEqual(np.sum(p*a),0,places=10)
        self.assertAlmostEqual(np.sum(p*tangent_rhs(self.box,p,.2,a,self.b).real),0,places=10)
    def test_residual_phase_identity(self):
        p=self.phi
        np.testing.assert_allclose(tangent_rhs(self.box,p,.3,p*0,p),1j*residual(self.box,p,.3),atol=1e-12)
    def test_zero_mode_rejected(self):
        with self.assertRaises(ValueError): omega_squared(0,1,.2)
    def test_invalid_grid(self):
        with self.assertRaises(ValueError): operators(self.box,self.phi,.2,self.a[0],self.b)
if __name__=='__main__': unittest.main()
