import unittest,json
from pathlib import Path
import numpy as np
from ttc_multimode import initial,trial,diagnostics
from ttc_dynamics import Box
class MultimodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=json.loads(Path(__file__).with_name('multimode-benchmark.json').read_text())['cases']
    def test_mass(self):
        b=Box(16,24,1)
        for k in ['pair','opposite','four','eight','diffuse','orbit']:self.assertAlmostEqual(b.mass(initial(b,k)),8)
    def test_phase(self):
        b=Box(16,24,1);self.assertGreater(np.linalg.norm(initial(b,'pair')-initial(b,'opposite')),1)
    def test_seed(self):
        b=Box(16,24,1);np.testing.assert_array_equal(initial(b,'eight'),initial(b,'eight'));self.assertFalse(np.allclose(initial(b,'eight'),initial(b,'eight',43)))
    def test_invalid(self):
        with self.assertRaises(ValueError):initial(Box(16),'invalid')
    def test_shell(self):
        b=Box(16,24,1);a=diagnostics(b,initial(b,'pair'));self.assertLessEqual(a['peak_core_fraction']+a['peak_shell_fraction'],1)
    def test_short(self):self.assertLess(trial('pair',16,T=.08)['mass_error'],1e-9)
    def test_cases(self):self.assertEqual(len(self.c),9)
    def test_benchmark_mass(self):self.assertTrue(all(c['mass_error']<1e-9 for c in self.c))
    def test_limits(self):self.assertTrue(all(not c['halo_validated'] for c in self.c))
    def test_refinement(self):self.assertEqual(self.c[7]['n'],48);self.assertEqual(self.c[7]['dt'],.02)
