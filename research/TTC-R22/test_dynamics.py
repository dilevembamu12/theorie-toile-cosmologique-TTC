import unittest
import numpy as np
from ttc_dynamics import Box
class DynamicsTests(unittest.TestCase):
    def test_poisson_mode(self):
        b=Box(16,10);x=np.arange(16)*b.dx;d=np.broadcast_to(2+np.cos(2*np.pi*x/10)[:,None,None],(16,)*3)
        np.testing.assert_allclose(b.potential(d),-(d-2)/(2*np.pi/10)**2,atol=1e-13)
    def test_uniform_source(self):
        b=Box(16);np.testing.assert_allclose(b.potential(np.ones((16,)*3)),0)
    def test_plane_wave(self):
        b=Box(16,10,.3);p=np.broadcast_to(np.exp(2j*np.pi*np.arange(16)/16)[:,None,None],(16,)*3).copy();t=.4
        np.testing.assert_allclose(b.step(p,t),p*np.exp(-1j*t*(.5*(2*np.pi/10)**2+.3)),atol=1e-13)
    def test_mass(self):
        b=Box(24,20,-.2);p=b.gaussian();self.assertAlmostEqual(b.mass(b.evolve(p,1,30)),2,places=11)
    def test_reverse(self):
        b=Box(16,20,.2);p=b.gaussian();np.testing.assert_allclose(b.step(b.step(p,.1),-.1),p,atol=1e-13)
    def test_energy(self):
        b=Box(24,20,.2);p=b.gaussian();q=b.evolve(p,1,50);self.assertLess(abs(b.diagnostics(q)['E']-b.diagnostics(p)['E']),1e-5)
    def test_temporal_order(self):
        b=Box(24,20,.2);p=b.gaussian();a,c,d=[b.evolve(p,1,s) for s in [10,20,40]];r=np.linalg.norm(a-c)/np.linalg.norm(c-d);self.assertTrue(3.8<r<4.2)
    def test_free_energy(self):
        b=Box(16,20,gravity=False);p=b.gaussian();self.assertAlmostEqual(b.diagnostics(p)['K'],b.diagnostics(b.evolve(p,1,10))['K'],places=12)
    def test_invalid(self):
        with self.assertRaises(ValueError):Box(4)
        with self.assertRaises(ValueError):Box().step(np.zeros((3,3)),1)
