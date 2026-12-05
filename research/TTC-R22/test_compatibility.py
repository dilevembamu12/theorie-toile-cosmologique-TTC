import unittest,json
import numpy as np
from ttc_compatibility import *
class CompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=json.loads((HERE/'compatibility-benchmark.json').read_text());cls.groups=load()
    def test_data(self):self.assertEqual(sum(map(len,self.groups.values())),86)
    def test_split(self):self.assertEqual(sum(2*len(d)//3 for d in self.groups.values()),56)
    def test_shape(self):
        x,y=template();np.testing.assert_allclose(shape(x*3,3),y)
    def test_inner(self):self.assertAlmostEqual(shape([.5],1)[0],template()[1][0]/4)
    def test_outer(self):
        with self.assertRaises(ValueError):shape([8.1],1)
    def test_no_holdout_fit(self):
        L=self.r['domain_min_L'];g={k:d.copy() for k,d in self.groups.items()}
        for d in g.values():d[2*len(d)//3:,1]+=1000
        self.assertEqual(fit(g,L,5),fit(self.groups,L,5))
    def test_physical_scaling(self):
        p=physical(5,100);q=physical(10,200)
        self.assertAlmostEqual(q['m_eV']/p['m_eV'],.25);self.assertAlmostEqual(q['g_eV_minus2']/p['g_eV_minus2'],.25);self.assertAlmostEqual(q['scalar_mass_sun']/p['scalar_mass_sun'],8)
    def test_common_mass(self):
        for x in self.r['results']['5.0']['common_mass']['galaxies'].values():self.assertAlmostEqual(x['m_eV']/2e-21,1)
    def test_reproduce_score(self):
        x=self.r['results']['5.0']['flexible'];L=x['L_kpc'];r=report(self.groups,L,{k:v[0] for k,v in fit(self.groups,L,5).items()},5);self.assertAlmostEqual(r['heldout_score'],x['heldout_score'],places=7)
    def test_negative_result(self):
        for x in self.r['results'].values():
            self.assertTrue(x['flexible']['rejected']);self.assertTrue(x['common_mass']['rejected']);self.assertIsNone(x['fixed_R21'])
        self.assertFalse(self.r['observational_validation']);self.assertFalse(self.r['cosmological_transfer_validated'])
