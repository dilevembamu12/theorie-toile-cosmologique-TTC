import unittest,json
from pathlib import Path
import numpy as np
from ttc_baryons import external,measure,trial
from ttc_dynamics import Box
class BaryonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=json.loads(Path(__file__).with_name('baryon-benchmark.json').read_text())
    def test_zero(self):self.assertTrue(np.all(external(Box(16),0)==0))
    def test_plummer(self):
        b=Box(16);np.testing.assert_allclose(external(b,2,0,2),-2/np.sqrt(b.r2+4))
    def test_center(self):self.assertAlmostEqual(external(Box(16),2,1.5,.5)[8,8,8],-1.)
    def test_symmetry(self):
        v=external(Box(16));np.testing.assert_allclose(v,v.swapaxes(0,1))
    def test_invalid(self):
        with self.assertRaises(ValueError):external(Box(16),2,1,-1)
    def test_energy_term(self):
        b=Box(16);p=b.gaussian();r=measure(b,p,external(b));self.assertLess(r['B'],0);self.assertAlmostEqual(r['E_total'],r['E']+r['B'])
    def test_mass_and_energy(self):
        for r in self.r['cases'].values():self.assertLess(r['mass_error'],1e-9);self.assertLess(r['energy_error'],1e-3)
    def test_contraction(self):
        c=self.r['cases'];self.assertLess(c['disk']['rows'][-1]['rms_radius'],c['none']['rows'][-1]['rms_radius'])
    def test_refinement(self):
        c=self.r['cases'];self.assertLess(abs(c['disk']['rows'][-1]['rms_radius']/c['disk_refined']['rows'][-1]['rms_radius']-1),1e-3)
    def test_short(self):self.assertLess(trial(n=16,T=.08)['mass_error'],1e-9)
    def test_limits(self):self.assertFalse(self.r['halo_validated']);self.assertFalse(self.r['live_baryons_validated'])
