import unittest
import numpy as np
from ttc_gpp import *

class GPPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={e:diagnostics(solve(e),e) for e in [-.2,0,.2,1,3]}
    def test_free_limit(self):
        self.assertAlmostEqual(self.rows[0]['mass'],2.0622374579,places=6)
        self.assertAlmostEqual(self.rows[0]['radius'],1.90332253,places=5)
    def test_virial(self):
        for d in self.rows.values():self.assertLess(abs(d['virial']),1e-6)
    def test_eigen_balance(self):
        for d in self.rows.values():self.assertLess(abs(d['eigen']),1e-6)
    def test_radius_sequence(self):
        self.assertTrue(np.all(np.diff([d['radius'] for d in self.rows.values()])>0))
    def test_dilation(self):
        self.assertTrue(all(d['dilation_curvature']>0 for d in self.rows.values()))
    def test_refine(self):
        d=diagnostics(solve(1,R=40,nodes=800,tol=1e-9),1)
        self.assertAlmostEqual(d['mass'],self.rows[1]['mass'],places=6)
    def test_baryons(self):
        d=diagnostics(solve(.2,Mb=1),.2,1)
        self.assertLess(abs(d['virial']),1e-6);self.assertLess(abs(d['eigen']),1e-6)
        self.assertLess(d['radius'],self.rows[.2]['radius'])
    def test_jeans(self):
        for B in [-.2,0,.2]:
            k=jeans(2,B,.1);self.assertAlmostEqual(k**4/16+B*k*k,4*np.pi*.1)
        self.assertLess(jeans(2,.2,.1),jeans(2,0,.1))
    def test_gaussian(self):
        self.assertEqual(len(gaussian_equilibria(1,0)),1)
        self.assertEqual(len(gaussian_equilibria(1,-100)),0)
        roots=gaussian_equilibria(1,-.1);self.assertEqual(len(roots),2)
        self.assertGreater(roots[0][1],0);self.assertLess(roots[1][1],0)
    def test_lifetime(self):
        self.assertAlmostEqual(lifetime(1e-22,1e-6),6.582119569e12,places=2)
        self.assertTrue(np.isinf(lifetime(1,0)))
    def test_invalid(self):
        with self.assertRaises(ValueError):solve(Mb=-1)
        with self.assertRaises(ValueError):jeans(0,0,1)
        with self.assertRaises(ValueError):lifetime(0,1)
