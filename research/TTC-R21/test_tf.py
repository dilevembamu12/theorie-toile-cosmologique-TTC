import unittest
import numpy as np
from ttc_tf import *
class TFTests(unittest.TestCase):
    def test_mass_fraction(self):
        np.testing.assert_allclose(fraction([0,1,2],1),[0,1,1]);self.assertAlmostEqual(fraction([.5],1)[0],1/np.pi)
    def test_monotone(self):self.assertTrue(np.all(np.diff(fraction(np.linspace(0,2,100),1))>=0))
    def test_central_limit(self):self.assertAlmostEqual(fraction([1e-5],1)[0]/(np.pi**2/3*1e-15),1,places=8)
    def test_kepler(self):
        d=np.array([[2,1,1,0,0,0],[4,1,1,0,0,0]]);v=predict(d,1,1e9);self.assertAlmostEqual(v[0]**2/v[1]**2,2)
    def test_counts(self):self.assertEqual(sum(len(d) for d in load().values()),86)
    def test_coupling_scaling(self):self.assertAlmostEqual(coupling(2e-21,2)/coupling(1e-21,1),16)
    def test_holdout(self):
        g=load();h={k:d.copy() for k,d in g.items()}
        for d in h.values():d[2*len(d)//3:,1]+=999
        self.assertEqual(fit(g),fit(h))
    def test_synthetic(self):
        d=np.column_stack([np.geomspace(.2,20,30),np.zeros(30),np.ones(30),np.zeros((30,3))]);d[:,1]=predict(d,5,1e10);R,M=fit({'synthetic':d});self.assertAlmostEqual(R,5,places=4);self.assertAlmostEqual(M['synthetic']/1e10,1,places=5)
    def test_rejection(self):
        r=run();self.assertTrue(all(x['rejected'] for x in r.values()));self.assertAlmostEqual(r['5.0']['heldout_score'],39.1000567445,places=4)
if __name__=='__main__':unittest.main(verbosity=2)
