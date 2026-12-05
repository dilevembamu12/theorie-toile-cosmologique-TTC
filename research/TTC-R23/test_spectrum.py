import pathlib,sys,unittest
import numpy as np
from scipy.sparse.linalg import aslinearoperator
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_spectrum import generator,dense_matrix,eigenpairs,diagnostics,uniform_spectrum
from ttc_perturbations import tangent_rhs

class Spectrum(unittest.TestCase):
    def setUp(self):
        self.box=Box(8,20.,.2)
        self.p=np.ones((8,8,8))
        self.op=generator(self.box,self.p,.2)
    def test_real_action(self):
        rng=np.random.default_rng(3)
        a,b=rng.normal(size=(2,8,8,8))
        y=tangent_rhs(self.box,self.p,.2,a,b)
        np.testing.assert_allclose(self.op@np.r_[a.ravel(),b.ravel()],np.r_[y.real.ravel(),y.imag.ravel()])
    def test_complex_extension(self):
        rng=np.random.default_rng(4)
        x,y=rng.normal(size=(2,1024))
        np.testing.assert_allclose(self.op@(x+1j*y),self.op@x+1j*(self.op@y))
    def test_uniform_modes(self):
        for mode in (1,2,3):
            f=np.broadcast_to(np.cos(2*np.pi*mode*np.arange(8)/8)[:,None,None],self.p.shape).ravel()
            z=np.r_[f,np.zeros_like(f)]
            k2=(2*np.pi*mode/20)**2
            np.testing.assert_allclose(self.op@(self.op@z),-(k2*k2/4+.2*k2-1)*z,atol=1e-10)
    def test_uniform_spectrum(self):
        s=uniform_spectrum(self.box,1.)
        self.assertEqual(len(s),1024)
        self.assertEqual(np.count_nonzero(s==0),2)
        self.assertGreater(s.real.max(),0)
        np.testing.assert_allclose(s[:512],-s[512:])
    def test_neutral_jordan(self):
        phase=np.r_[np.zeros(512),np.ones(512)]
        amplitude=np.r_[np.ones(512),np.zeros(512)]
        np.testing.assert_allclose(self.op@phase,0,atol=1e-12)
        np.testing.assert_allclose(self.op@amplitude,-.4*phase,atol=1e-12)
    def test_diagnostics(self):
        d=diagnostics(self.box,self.p,.2)
        self.assertLess(d['stationary_residual'],1e-12)
        self.assertLess(d['phase_residual'],1e-12)
        p=self.p.copy();p[0,0,0]=1.1
        d=diagnostics(self.box,p,.2)
        self.assertGreater(d['stationary_residual'],0)
        self.assertAlmostEqual(d['phase_residual'],d['stationary_residual'])
    def test_dense_and_cap(self):
        op=aslinearoperator(np.array([[0.,2.],[3.,0.]]))
        np.testing.assert_allclose(dense_matrix(op),[[0,2],[3,0]])
        with self.assertRaises(ValueError):dense_matrix(self.op,100)
    def test_eigenpair_residual(self):
        op=aslinearoperator(np.diag([-4.,-2.,0.,1.,3.,5.]))
        vals,vecs,err=eigenpairs(op,2)
        np.testing.assert_allclose(vals,[5,3],atol=1e-8)
        self.assertLess(err.max(),1e-8)
    def test_no_gravity(self):
        b=Box(8,20.,0.,False)
        s=uniform_spectrum(b,1.)
        np.testing.assert_allclose(s.real,0)
        np.testing.assert_allclose(abs(s[:512]),b.k2.ravel()/2)
if __name__=='__main__':unittest.main()
