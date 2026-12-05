import unittest
import numpy as np
from ttc_interacting_growth import *
class Tests(unittest.TestCase):
    def test_free_R19(self):
        m,S,u=parameters(2e-21,0); r=evolve(30,2e-21,0); q=growth(30/u,m); np.testing.assert_allclose(r['dm'],q['dm'],rtol=1e-8)
    def test_zero_fraction(self):
        r=evolve(20,2e-21,12,fs=0); q=evolve(20,2e-21,0,fs=0); np.testing.assert_allclose(r['dm'],q['dm'],rtol=1e-8)
    def test_zero_k(self):
        np.testing.assert_allclose(evolve(0,2e-21,12)['dm'],evolve(0,2e-21,0)['dm'])
    def test_jeans_balance(self):
        m,S,u=parameters(2e-21,12); a=.05;k=jeans(a,2e-21,12)/u; self.assertAlmostEqual((k**4/(4*m*m*a**4)+S*k*k/a**5)/(1.5*.3/a**3),1.)
    def test_jeans_sign(self):
        self.assertLess(jeans(.05,2e-21,12),jeans(.05,2e-21,0));self.assertGreater(jeans(.05,2e-21,-12),jeans(.05,2e-21,0))
    def test_refinement(self):
        r=evolve(50,2e-21,12); q=evolve(50,2e-21,12,rtol=1e-11,atol=1e-13);np.testing.assert_allclose(r['dm'],q['dm'],rtol=1e-7,atol=1e-9)
    def test_domain(self):
        with self.assertRaises(ValueError):evolve(1e-8,2e-21,12)
        with self.assertRaises(ValueError):evolve(10,2e-21,1e8)
    def test_sign_growth(self):
        f=evolve(10,2e-21,0)['dm'][-1]; self.assertLess(evolve(10,2e-21,12)['dm'][-1],f);self.assertGreater(evolve(10,2e-21,-12)['dm'][-1],f)
    def test_contact_scaling(self):
        self.assertAlmostEqual(parameters(2e-21,24)[1]/parameters(2e-21,12)[1],4.)
if __name__=='__main__':unittest.main(verbosity=2)
