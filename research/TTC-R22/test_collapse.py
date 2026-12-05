import unittest,json
from pathlib import Path
from ttc_collapse import trial
class CollapseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=json.loads(Path(__file__).with_name('collapse-benchmark.json').read_text());cls.c=cls.r['cases'];cls.f=cls.r['refinements']
    def test_mass(self):self.assertTrue(all(c['max_mass_error']<1e-10 for c in self.c+self.f))
    def test_free_control(self):self.assertGreater(self.c[3]['rows'][-1]['rms_radius'],self.c[3]['rows'][0]['rms_radius']);self.assertLess(self.c[3]['max_energy_error'],1e-10)
    def test_repulsive_contraction(self):self.assertLess(self.c[2]['min_radius'],.7*self.c[2]['rows'][0]['rms_radius'])
    def test_repulsive_energy(self):self.assertLess(self.c[2]['max_energy_error'],1e-4)
    def test_underresolution_flag(self):self.assertTrue(all(c['max_high_k_fraction']>.1 for c in self.c[:2]));self.assertGreater(self.c[1]['max_energy_error'],.01)
    def test_time_refinement(self):self.assertLess(self.f[1]['max_energy_error'],self.c[1]['max_energy_error']/3)
    def test_spatial_warning(self):self.assertGreater(abs(self.f[0]['rows'][-1]['rms_radius']/self.c[1]['rows'][-1]['rms_radius']-1),.04)
    def test_reproduce_short(self):
        c=trial(n=16,T=.2);self.assertLess(c['max_mass_error'],1e-12);self.assertEqual(c['rows'][-1]['t'],.2)
    def test_no_physical_claim(self):self.assertFalse(self.r['halo_formation_validated']);self.assertFalse(self.r['relaxation_validated']);self.assertFalse(self.r['isolated_binding_validated'])
    def test_invalid(self):
        with self.assertRaises(ValueError):trial(T=0)
if __name__=='__main__':unittest.main()
