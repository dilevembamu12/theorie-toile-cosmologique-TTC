import pathlib,sys,unittest
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_constrained import project,refine,constrained_ops,curvature,symmetric_dense,translation_residuals
from ttc_spectrum import generator,dense_matrix
from ttc_perturbations import omega_squared

class Constrained(unittest.TestCase):
    def setUp(self):
        self.b=Box(8,20.,.2,False)
        self.p=np.ones((8,8,8))
    def test_projection(self):
        p=self.p.ravel();x=np.arange(p.size,dtype=float)
        q=project(p,x)
        self.assertAlmostEqual(np.dot(p,q),0)
        np.testing.assert_allclose(project(p,q),q)
    def test_refine_exact(self):
        p,mu,d=refine(self.b,self.p)
        self.assertTrue(d['converged'])
        self.assertAlmostEqual(mu,.2)
        np.testing.assert_allclose(p,self.p)
    def test_refine_descent(self):
        p=self.p.copy();p[0,0,0]=1.05
        q,mu,d=refine(self.b,p,tol=1e-7,maxiter=500)
        self.assertLess(d['residual'],d['initial_residual']*1e-3)
        self.assertAlmostEqual(self.b.mass(q),self.b.mass(p),places=9)
        self.assertLessEqual(self.b.diagnostics(q)['E'],self.b.diagnostics(p)['E'])
    def test_curvature_uniform(self):
        d=curvature(self.b,self.p,.2,count=3)
        k2=(2*np.pi/20)**2
        for name,expected in [('minus',k2/2),('plus',k2/2+.4)]:
            for m in d[name]:
                self.assertAlmostEqual(m['value'],expected,places=7)
                self.assertLess(m['residual'],1e-7)
                self.assertLess(m['mass_overlap'],1e-8)
    def test_dense_uniform(self):
        vals=symmetric_dense(self.b,self.p,.2)
        expected=np.sort(omega_squared(self.b.k2[self.b.k2>0],1.,.2,False))
        np.testing.assert_allclose(vals,expected,atol=1e-9)
    def test_dense_gravity_instability(self):
        b=Box(8,20.,.2)
        vals=symmetric_dense(b,self.p,.2)
        expected=np.sort(omega_squared(b.k2[b.k2>0],1.,.2))
        np.testing.assert_allclose(vals,expected,atol=1e-9)
        self.assertLess(vals[0],0)
    def test_dense_gate(self):
        with self.assertRaises(ValueError):symmetric_dense(self.b,self.p,10.)
    def test_translation_uniform(self):
        self.assertEqual(translation_residuals(self.b,self.p,.2),[None]*3)
    def test_dense_bdg_crosscheck(self):
        # Full generator retains the phase/amplitude zero sector.
        b=Box(8,20.,.2,False)
        # Small invariant Fourier block independently assembled by generator actions.
        f=np.broadcast_to(np.cos(2*np.pi*np.arange(8)/8)[:,None,None],self.p.shape).ravel()
        f=f/np.linalg.norm(f);z=np.zeros_like(f)
        Q=np.column_stack((np.r_[f,z],np.r_[z,f]))
        op=generator(b,self.p,.2)
        mat=Q.T@op.matmat(Q)
        roots=np.linalg.eigvals(mat)
        k2=(2*np.pi/20)**2
        np.testing.assert_allclose(np.sort(abs(roots)**2),[omega_squared(k2,1.,.2,False)]*2)
if __name__=='__main__':unittest.main()
