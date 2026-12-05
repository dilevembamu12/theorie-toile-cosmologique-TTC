import json, unittest
from pathlib import Path
import numpy as np
from ttc_refinement import fast_trial
from ttc_collapse import trial

class RefinementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=json.loads(Path(__file__).with_name('refinement-benchmark.json').read_text());cls.c=cls.r['cases']
    def test_all_cases(self):self.assertEqual(set(self.c),{'base','time','space','joint','box','long','long_refined'})
    def test_cached_step_equivalence(self):
        a=fast_trial(n=16,T=.2,dt=.04); b=trial(eta=1,n=16,T=.2,dt=.04)
        for k in ['mass','E','rms_radius','peak_density','core_fraction']: self.assertAlmostEqual(a['rows'][-1][k],b['rows'][-1][k],places=11)
    def test_mass(self):self.assertTrue(all(c['max_mass_error']<1e-10 for c in self.c.values()))
    def test_energy_order(self):self.assertTrue(3.8<self.c['base']['max_energy_error']/self.c['time']['max_energy_error']<4.2)
    def test_joint_radius(self):self.assertLess(self.r['relative_differences']['joint']['rms_radius'],1e-4)
    def test_spectral_refinement(self):self.assertLess(self.c['space']['max_high_k_fraction'],self.c['base']['max_high_k_fraction']/20)
    def test_core_discretization_warning(self):self.assertGreater(self.r['relative_differences']['space']['core_fraction'],.03)
    def test_box_dependence(self):self.assertGreater(self.r['relative_differences']['box']['rms_radius'],.02)
    def test_reexpansion(self):
        self.assertGreater(self.c['long_refined']['rows'][-1]['rms_radius'],1.5*self.c['space']['rows'][-1]['rms_radius']);self.assertLess(self.c['long_refined']['rows'][-1]['core_fraction'],.15)
    def test_long_resolution(self):self.assertLess(abs(self.c['long']['rows'][-1]['rms_radius']/self.c['long_refined']['rows'][-1]['rms_radius']-1),.001)
    def test_no_claim(self):self.assertFalse(any(self.r[k] for k in ['isolated_binding_validated','asymptotic_relaxation_validated','halo_formation_validated']))
    def test_invalid(self):
        with self.assertRaises(ValueError):fast_trial(T=0)
