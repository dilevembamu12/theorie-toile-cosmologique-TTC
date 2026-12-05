import pathlib,sys,unittest
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_translation import translation_basis,analyze

class Translation(unittest.TestCase):
    def setUp(self):
        self.b=Box(8,20.,.2,False)
        x=2*np.pi*np.arange(8)/8
        X,Y,Z=np.meshgrid(x,x,x,indexing='ij')
        self.p=2+.2*np.cos(X)+.3*np.cos(Y)+.4*np.cos(Z)
    def test_uniform_rank_zero(self):
        self.assertEqual(translation_basis(self.b,np.ones((8,8,8))).shape,(512,0))
    def test_rank_and_orthogonality(self):
        Q=translation_basis(self.b,self.p)
        self.assertEqual(Q.shape,(512,3))
        np.testing.assert_allclose(Q.T@Q,np.eye(3),atol=1e-12)
        np.testing.assert_allclose(Q.T@self.p.ravel(),0,atol=1e-12)
    def test_single_direction(self):
        p=np.broadcast_to(1+.2*np.cos(2*np.pi*np.arange(8)/8)[:,None,None],(8,8,8))
        self.assertEqual(translation_basis(self.b,p).shape[1],1)
    def test_uniform_spectrum(self):
        d=analyze(self.b,np.ones((8,8,8)),.2,count=3)
        self.assertTrue(d['all_modes_accepted'])
        self.assertFalse(d['spectral_stability_validated'])
        for m in d['modes']:
            self.assertAlmostEqual(m['value'],.4+(2*np.pi/20)**2/2,places=7)
            self.assertEqual(m['translation_overlap'],0)
    def test_exclusion_and_leakage(self):
        d=analyze(self.b,self.p,.2,count=3,exclude=True)
        self.assertEqual(d['rank'],3)
        self.assertGreaterEqual(d['leakage'],0)
        for m in d['modes']:
            self.assertLess(m['translation_overlap'],1e-12)
            self.assertLess(m['mass_overlap'],1e-8)
            self.assertGreaterEqual(m['full_residual']+1e-12,m['projected_residual'])
    def test_partial_results_preserved(self):
        d=analyze(self.b,self.p,.2,count=3,tol=1e-12,maxiter=1)
        self.assertEqual(len(d['modes']),3)
        self.assertFalse(d['all_modes_accepted'])
        self.assertFalse(d['spectral_stability_validated'])
if __name__=='__main__':unittest.main()
