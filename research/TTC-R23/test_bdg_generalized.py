import pathlib,sys,unittest
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_bdg_generalized import solve
from ttc_constrained import symmetric_dense
from ttc_perturbations import omega_squared

class GeneralizedBdG(unittest.TestCase):
    def setUp(self):
        self.p=np.ones((8,8,8))
        self.b=Box(8,20.,.2,False)
    def test_uniform_stable(self):
        r=solve(self.b,self.p,.2,count=4)
        self.assertEqual(r['status'],'computed_partial')
        self.assertTrue(r['positivity_screen']['passed'])
        self.assertFalse(r['spectral_stability_validated'])
        expected=np.sort(omega_squared(self.b.k2[self.b.k2>0],1.,.2,False))[:4]
        np.testing.assert_allclose([m['omega_squared'] for m in r['modes']],expected,atol=1e-7)
        self.assertTrue(all(m['accepted'] and m['s_real']==0 for m in r['modes']))
    def test_uniform_gravity(self):
        b=Box(8,20.,.2)
        r=solve(b,self.p,.2,count=4)
        expected=symmetric_dense(b,self.p,.2)[:4]
        self.assertEqual(r['status'],'computed_partial')
        np.testing.assert_allclose([m['omega_squared'] for m in r['modes']],expected,atol=1e-7)
        self.assertTrue(all(m['accepted'] and m['s_real']>0 for m in r['modes']))
    def test_stationary_gate(self):
        p=self.p.copy();p[0,0,0]=1.05
        r=solve(self.b,p,.2,count=3)
        self.assertEqual(r['status'],'stationary_gate_failed')
        self.assertEqual(r['modes'],[])
    def test_inverse_diagnostics(self):
        r=solve(self.b,self.p,.2,count=3)
        self.assertGreater(r['inverse_diagnostics']['calls'],0)
        self.assertLessEqual(r['inverse_diagnostics']['max_relative_residual'],1e-9)
    def test_mass_and_full_residual(self):
        r=solve(self.b,self.p,.2,count=3)
        self.assertEqual(len(r['modes']),3)
        for m in r['modes']:
            self.assertLessEqual(m['mass_overlap'],1e-8)
            self.assertLessEqual(m['full_residual'],1e-7)
    def test_invalid_background(self):
        for p in [np.zeros_like(self.p),self.p.astype(complex),self.p[:2]]:
            with self.assertRaises(ValueError):solve(self.b,p,.2,count=3)
    def test_positivity_gate(self):
        # Excited exact real Fourier wave of the free Schrodinger operator:
        # lower kinetic modes remain in its mass tangent.
        b=Box(8,20.,0.,False)
        p=np.broadcast_to(np.cos(2*np.pi*np.arange(8)/8)[:,None,None],self.p.shape).copy()
        r=solve(b,p,.5*(2*np.pi/20)**2,count=3)
        self.assertEqual(r['status'],'positivity_screen_failed')
        self.assertLess(min(r['positivity_screen']['values']),0)
    def test_zero_mode_not_accepted(self):
        # Set eta so first nonzero Fourier shell has omega^2=0.
        k2=(2*np.pi/20)**2
        b=Box(8,20.,-k2/4,False)
        r=solve(b,self.p,b.eta,count=3)
        self.assertEqual(r['status'],'computed_partial')
        for m in r['modes']:
            self.assertLess(abs(m['omega_squared']),1e-10)
            self.assertFalse(m['accepted'])
            self.assertIsNone(m['full_residual'])

    def test_uniform_translation_overlap(self):
        r=solve(self.b,self.p,.2,count=3)
        self.assertEqual(r['translation_rank'],0)
        self.assertTrue(all(m['translation_overlap']==0 for m in r['modes']))
        self.assertTrue(all(m['sign_resolved'] for m in r['modes']))
    def test_stationary_gate_stricter(self):
        p=self.p.copy();p[0,0,0]+=1e-8
        r=solve(self.b,p,.2,count=3,stationary_tol=1e-12)
        self.assertEqual(r['status'],'stationary_gate_failed')
    def test_invalid_oversampling(self):
        with self.assertRaises(ValueError):solve(self.b,self.p,.2,count=3,oversample=1)

if __name__=='__main__':unittest.main()
