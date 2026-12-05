import unittest
import numpy as np
from ttc_viability import embed, candidates, central_diagnostics, run
from ttc_tf import coupling, HBAR, YEAR

class ViabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run();cls.x=cls.r['embedding'];cls.b=cls.r['reference_beta'];cls.l=cls.r['reference_lam']
    def test_physical_mass(self):self.assertAlmostEqual(self.x['m_eV']/2e-21,1.,places=12)
    def test_physical_coupling(self):self.assertAlmostEqual(self.x['g_eV_minus2']/coupling(2e-21,self.r['R_kpc']),1.,places=12)
    def test_invariant(self):
        z=embed(self.b,self.l,4e-21,2.);self.assertAlmostEqual(z['Q']/self.x['Q'],1.,places=12)
    def test_width_identity(self):self.assertAlmostEqual(self.x['width_eV']*self.x['Q']/(self.x['g_eV_minus2']*self.x['m_eV']**3),1.,places=12)
    def test_lifetime(self):self.assertGreater(self.x['lifetime_years'],1.38e10)
    def test_detuning(self):self.assertGreaterEqual(self.x['detuning'],.1)
    def test_dilute_central(self):
        for d in self.r['galaxies'].values():self.assertLess(d['amplitude_over_v'],.01);self.assertLess(d['compactness'],1e-5);self.assertLess(d['quantum_to_contact'],1e-5)
    def test_no_empirical_claim(self):self.assertTrue(self.r['galaxy_rejected']);self.assertFalse(self.r['observationally_viable']);self.assertFalse(self.r['collective_stability_validated'])
    def test_invalid(self):
        with self.assertRaises(ValueError):embed(1,0,2e-21,1)
        with self.assertRaises(ValueError):embed(self.b,self.l,0,1)
