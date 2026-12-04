import unittest
import numpy as np
from ttc_interactions import modes,match,scan
class Tests(unittest.TestCase):
    def test_spectrum(self):np.testing.assert_allclose(modes(1.5,1,.5,1)[0],[2-np.sqrt(2),2+np.sqrt(2)])
    def test_decoupled(self):
        r=match(1,1,0,1);np.testing.assert_allclose(r['effective'],[0,-24]);np.testing.assert_allclose(r['g'],[0,-1.5])
    def test_width(self):
        r=match(1.5,1,.5,1);m=np.sqrt(r['m2']);np.testing.assert_allclose(r['goldstone_width'],m**3*np.array(r['radial_fraction'])/(32*np.pi))
    def test_symmetry(self):
        a=match(1.5,1,.5,1);b=match(1.5,1,-.5,1);np.testing.assert_allclose(a['g'],b['g'])
    def test_invalid(self):
        with self.assertRaises(ValueError):match(1,1,1,1)
    def test_tensor(self):
        m,O,C,L=modes(1.5,1,.5,1);q=np.array([.2,-.3]);s,t=O@q
        U=1.5*(2*s+s*s)**2/4+t*t/2+.5*(2*s+s*s)*t
        self.assertAlmostEqual(U,np.dot(m,q*q)/2+np.einsum('ijk,i,j,k',C,q,q,q)/6+np.einsum('ijkl,i,j,k,l',L,q,q,q,q)/24)
    def test_scan(self):
        r=scan();self.assertEqual(sum(r['counts'][0].values())+r['skipped'],6561);self.assertEqual(sum(r['counts'][1].values())+r['skipped'],6561)
if __name__=='__main__':unittest.main()
