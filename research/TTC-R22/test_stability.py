import unittest,json
from pathlib import Path
import numpy as np
from ttc_dynamics import Box
from ttc_stability import stationary,perturb,residual,trial
class StabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=Box(16,20,0);cls.p=stationary(cls.b,2,200);cls.data=json.loads(Path(__file__).with_name('stability-benchmark.json').read_text())
    def test_mass_normalization(self):self.assertAlmostEqual(self.b.mass(self.p),2,places=12)
    def test_perturbation_mass(self):
        for k in ['radial','quadrupole']:self.assertAlmostEqual(self.b.mass(perturb(self.b,self.p,k)),2,places=12)
    def test_relaxation(self):self.assertLess(residual(self.b,self.p)[0],residual(self.b,self.b.gaussian())[0])
    def test_control(self):np.testing.assert_array_equal(perturb(self.b,self.p,'control'),self.p)
    def test_invalid(self):
        with self.assertRaises(ValueError):perturb(self.b,self.p,'bad')
    def test_quadrupole(self):
        r=trial(self.b,self.p,'quadrupole',.2,.04);self.assertGreater(abs(r['rows'][0]['quadrupole']),.01)
    def test_benchmark_conservation(self):
        for c in self.data['cases']:
            for t in c['trials']:self.assertLess(t['max_mass_error'],1e-10);self.assertLess(t['max_energy_error'],1e-4)
    def test_benchmark_time_refinement(self):
        r=self.data['temporal_check'];self.assertLess(abs(r['coarse']['rms_radius']-r['fine']['rms_radius']),1e-4)
    def test_scope(self):self.assertFalse(self.data['spectral_stability_validated']);self.assertFalse(self.data['halo_formation_validated'])
