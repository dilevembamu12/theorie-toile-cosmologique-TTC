import unittest,json
from pathlib import Path
import numpy as np
from ttc_dynamics import Box
from ttc_observables import observables
class ObservableTests(unittest.TestCase):
    def setUp(self):self.b=Box(32,24,1);self.p=self.b.gaussian(8,2)
    def test_uniform(self):
        o=observables(self.b,np.ones((32,)*3));np.testing.assert_allclose(o['v2_scalar'],0,atol=1e-12)
    def test_baryon(self):
        o=observables(self.b,self.p,2,1.5,.5);r=np.array(o['radius']);np.testing.assert_allclose(o['v2_baryon'],2*r*r/(r*r+4)**1.5)
    def test_sum(self):
        o=observables(self.b,self.p,2);np.testing.assert_allclose(o['v2_total'],np.array(o['v2_scalar'])+o['v2_baryon'])
    def test_projection(self):
        o=observables(self.b,self.p);m=np.array(o['projected_mass']);self.assertTrue(np.all(np.diff(m)>=0));self.assertLessEqual(m[-1],8.00000001)
    def test_gaussian_projection(self):
        o=observables(self.b,self.p);r=np.array(o['radius']);np.testing.assert_allclose(o['projected_mass'],8*(1-np.exp(-r*r/4)),rtol=.06)
    def test_lensing_proxy(self):
        o=observables(self.b,self.p);np.testing.assert_allclose(o['c2_alpha_scalar_proxy'],4*np.array(o['projected_mass'])/o['radius'])
    def test_contrast(self):
        o=observables(self.b,self.p);r=np.array(o['radius']);np.testing.assert_allclose(o['projected_contrast_mass'],np.array(o['projected_mass'])-8*np.pi*r*r/24**2)
    def test_invalid(self):
        with self.assertRaises(ValueError):observables(self.b,self.p,radii=[0,1])
    def test_benchmark(self):
        z=json.loads(Path(__file__).with_name('observables-benchmark.json').read_text());self.assertFalse(z['isolated_lensing_validated']);self.assertFalse(z['circular_orbits_validated']);self.assertFalse(z['observational_validation']);self.assertEqual(len(z['cases']),3)
    def test_refinement(self):
        z=json.loads(Path(__file__).with_name('observables-benchmark.json').read_text())['cases'];a=np.array(z['disk']['rows'][-1]['v2_total']);b=np.array(z['disk_refined']['rows'][-1]['v2_total']);self.assertLess(max(abs(a/b-1)),.04)
