import unittest
from ttc_dimensional_checker import *
class TestTTC(unittest.TestCase):
    def test_potentials(self):
        for u in (U,UR): self.assertEqual(dim(u),4)
    def test_gradients(self):
        for u in (U,UR):
            for x in (G,T): self.assertEqual(dim(s.diff(u,x)),3)
    def test_original_dimensions_fail(self):
        old=D.copy()
        try:
            D[b]=0; D[l]=-2
            with self.assertRaises(ValueError):dim(U)
        finally:D.update(old)
    def test_velocity(self):
        self.assertEqual(dim(N*C**2/(v**2*r**2)),0)
        self.assertNotEqual(dim(N*v**2*r**2),0)
    def test_vacuum(self):
        for x in (G,T):self.assertEqual(s.diff(UR,x).subs({G:v,T:w}),0)
        self.assertEqual(s.diff(U,T).subs({G:v,T:w}),l*v**2)
    def test_square_completion(self):
        q=b/2*(T-w+l/b*(G**2-v**2))**2+(a/4-l**2/(2*b))*(G**2-v**2)**2
        self.assertEqual(s.expand(UR-q),0)
    def test_phase_metric(self):
        self.assertEqual(dim(G**2*s.exp(xi*(T-w)/M)),2)
        with self.assertRaises(ValueError):dim(s.exp(T))
    def test_hessian(self):
        h=s.hessian(UR,(G,T)).subs({G:v,T:w})
        self.assertEqual(s.expand(h.det()-2*v**2*(a*b-2*l**2)),0)
if __name__=='__main__':unittest.main()
