import unittest
import numpy as np
from ttc_calibration import *
from ttc_selfgrav import projected_mass

class CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups,cls.cc=load_data();cls.sol=solve_ground()
    def test_input_hashes(self):
        verify_inputs();self.assertEqual(len(FILES),3)
    def test_counts(self):
        self.assertEqual({k:len(v) for k,v in self.groups.items()},{'DDO154':12,'NGC3198':43,'NGC6503':31});self.assertEqual(len(self.cc),32)
    def test_split(self):
        self.assertEqual(sum(len(split(d)[0]) for d in self.groups.values()),56)
        self.assertEqual(sum(len(split(d)[1]) for d in self.groups.values()),30)
        for d in self.groups.values():self.assertLess(split(d)[0][-1,0],split(d)[1][0,0])
    def test_signed_baryons(self):
        d=np.array([[1,10,1,-3,4,5.]])
        self.assertAlmostEqual(baryon2(d)[0],-9+8+17.5)
    def test_velocity_sum(self):
        d=np.array([[1,10,1,3,4,0.]])
        np.testing.assert_allclose(vtotal(d,8),[5.])
    def test_half_mass_velocity(self):
        m=1e-22;R=1.;diag=diagnostics_cached(self.sol)
        M=diag['mass']*diag['half_mass_radius']*H_BAR**2/(G*(m*EV_J/C**2)**2*(R*MPC/1000))
        self.assertAlmostEqual(core2(self.sol,[R],m,R)[0]/(G*M/2/(R*MPC/1000)/1e6),1.,places=5)
    def test_core_mass_scaling(self):
        r=np.array([.2,1.,4.]);np.testing.assert_allclose(core2(self.sol,r,2e-22,1.),core2(self.sol,r,1e-22,1.)/4,rtol=1e-10)
    def test_core_kepler_tail(self):
        v=core2(self.sol,[100,200],1e-22,1.);self.assertAlmostEqual(v[0]/v[1],2.)
    def test_same_profile_lensing(self):
        s=.01;d=diagnostics_cached(self.sol);b=2*d['half_mass_radius']/s
        _,_,M,_=profile(self.sol,b,s)
        self.assertGreaterEqual(projected_mass(self.sol,b,s),M)
        self.assertLessEqual(projected_mass(self.sol,b,s),s*d['mass']*(1+1e-9))
    def test_nfw_normalization(self):
        np.testing.assert_allclose(nfw2([2.],2.,70.),[4900.])
    def test_nfw_synthetic_recovery(self):
        r=np.geomspace(.5,20,30);d=np.column_stack([r,np.sqrt(nfw2(r,3,65)),np.ones_like(r),np.zeros((len(r),3))]);np.testing.assert_allclose(fit_nfw(d),[3.,65.],rtol=1e-6)
    def test_core_synthetic_recovery(self):
        r=np.geomspace(.3,15,20);d=np.column_stack([r,np.sqrt(core2(self.sol,r,1e-22,2.)),np.ones_like(r),np.zeros((len(r),3))]);R,score=fit_core(self.sol,d,1e-22);self.assertAlmostEqual(R,2.,places=5);self.assertLess(score,1e-8)
    def test_holdout_isolation(self):
        d=self.groups['DDO154']; altered=d.copy();altered[len(split(d)[0]):,1]+=1000
        r=fit_common(self.sol,{'x':d},grid=[-23,-22]);s=fit_common(self.sol,{'x':altered},grid=[-23,-22]);self.assertEqual(r,s)
    def test_cc_normalization(self):
        self.assertAlmostEqual(H_model(0,70.,.3),70.)
    def test_cc_split_and_recovery(self):
        x=fit_cc(self.cc);self.assertEqual((x['n_train'],x['n_test']),(25,7));self.assertFalse(x['mass_identifiable']);self.assertTrue(50<x['H0']<90)
    def test_cc_holdout_isolation(self):
        x=self.cc.copy();x[x[:,0]>=1,1]+=1000;self.assertEqual(fit_cc(x)['H0'],fit_cc(self.cc)['H0'])
    def test_conditional_mass_grid(self):
        x=fit_common(self.sol,{'x':self.groups['DDO154']},grid=[-22,-21,-20],min_mass=FDM_LIMIT);self.assertEqual(x[0],1e-20);self.assertEqual(len(x[2]),1)
    def test_benchmark_results(self):
        import json
        r=json.loads((BASE/'benchmark-results.json').read_text())
        for floor,x in r['rotation'].items():
            self.assertTrue(x['free']['core_rejected']);self.assertTrue(x['restricted']['core_rejected'])
            self.assertLess(x['free']['m_eV'],FDM_LIMIT);self.assertGreaterEqual(x['restricted']['m_eV'],FDM_LIMIT)
        self.assertFalse(r['full_joint_likelihood']);self.assertFalse(r['galactic_lensing_validated'])

if __name__=='__main__':unittest.main(verbosity=2)
