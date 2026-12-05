import pathlib,sys,unittest
import numpy as np
from scipy.linalg import expm
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_bdg_temporal import integrate,nonlinear_difference,probes,trace

class TemporalBdG(unittest.TestCase):
    def setUp(self):
        self.p=np.ones((8,8,8))
        self.f=np.broadcast_to(np.cos(2*np.pi*np.arange(8)/8)[:,None,None],self.p.shape).ravel().copy()
        self.f/=np.linalg.norm(self.f)
        self.z=np.r_[self.f,np.zeros_like(self.f)]
        self.t=np.linspace(0,2,9)
    def reference(self,gravity):
        b=Box(8,20.,.2,gravity)
        k2=(2*np.pi/20)**2
        lm=k2/2; lp=lm+.4-(2/k2 if gravity else 0)
        J=np.array([[0,lm],[-lp,0]])
        exact=np.array([np.kron(expm(t*J)@np.array([1.,0.]),self.f) for t in self.t])
        y,d=integrate(b,self.p,.2,self.z,self.t,rtol=1e-10)
        self.assertTrue(d['success'])
        self.assertLess(np.max(np.linalg.norm(y-exact,axis=1)/np.linalg.norm(exact,axis=1)),1e-6)
    def test_oscillation(self):self.reference(False)
    def test_jeans(self):self.reference(True)
    def test_phase_neutral(self):
        b=Box(8,20.,.2,False)
        z=probes(b,self.p)['phase']
        y,d=integrate(b,self.p,.2,z,self.t)
        self.assertTrue(d['success'])
        np.testing.assert_allclose(y,np.tile(z,(len(self.t),1)),atol=1e-10)
    def test_nonlinear_centered(self):
        b=Box(8,20.,.2,False)
        t=np.linspace(0,.2,3)
        y,d=integrate(b,self.p,.2,self.z,t,rtol=1e-10)
        q,m=nonlinear_difference(b,self.p,.2,self.z,t,eps=1e-4,dt=.005)
        self.assertLess(np.max(np.linalg.norm(q-y,axis=1)),1e-6)
        self.assertLess(max(max(r['mass_errors']) for r in m['diagnostics']),1e-10)
    def test_probe_and_trace(self):
        b=Box(8,20.,.2,False)
        p=probes(b,self.p)
        self.assertEqual(set(p),{'phase','mass_tangent'})
        self.assertAlmostEqual(float(self.p.ravel()@p['mass_tangent'][:self.p.size]),0.)
        r=trace(b,self.p,self.z,[self.z])[0]
        self.assertAlmostEqual(r['signed_projection'],1.)
        self.assertLess(r['orthogonal_leakage'],1e-12)
    def test_invalid(self):
        b=Box(8,20.,.2,False)
        for t in [[1,2],[0,0],[0,float('nan')]]:
            with self.assertRaises(ValueError):integrate(b,self.p,.2,self.z,t)
        with self.assertRaises(ValueError):nonlinear_difference(b,self.p,.2,self.z,self.t,eps=0)

if __name__=='__main__':unittest.main()
