import unittest
import numpy as np
import sympy as s
from ttc_cosmology import *
from ttc_gravity import flrw

class CosmologyTests(unittest.TestCase):
    def test_constraint_identity(self):
        H,k,a,M,K,rb,rc,rr,J=s.symbols('H k a M K rb rc rr J')
        dH=-(rb+rc+4*rr/3+2*K)/(2*M**2)+k/a**2
        dC=6*M**2*H*(dH-k/a**2)-(-3*H*(rb+rc)+J)-(-4*H*rr)-(-6*H*K-J)
        self.assertEqual(s.simplify(dC),0)
    def test_exchange_sign(self):
        model=Model(); f=Fluids(baryon=.2,cg=.3,ct=.4);u=np.array([1.1,.2,.1]);p=np.array([.1,.2,-.3]);H=.4;h=1e-6
        rb=f.densities(model,u,0)[0]
        derivative=(f.densities(model,u+h*p,h*H)[0]-f.densities(model,u-h*p,-h*H)[0])/(2*h)
        self.assertAlmostEqual(derivative,-3*H*rb+rb*f.b(u)@p,places=9)
    def test_coupling_u1(self):
        f=Fluids(cg=.2,ct=.3);u=np.array([1.1,.4,.2]);b=f.b(u)
        self.assertAlmostEqual(-u[1]*b[0]+u[0]*b[1],0)
    def test_r14_limit(self):
        m=Model(); u=[1.1,.1,.08];p=[.02,.2,-.03]
        r=evolve(m,Fluids(),u,p,duration=2,points=401);o=flrw(m,u,p,end=2)
        np.testing.assert_allclose(r['u'],o['u'],atol=1e-9);np.testing.assert_allclose(r['H'],o['H'],atol=1e-9)
    def test_lcdm_recovery(self):
        m=Model(Lambda=3*.69991);f=Fluids(baryon=.15,cold=.75,radiation=.00027)
        r=evolve(m,f,[1,0,0],[0,0,0],duration=2)
        np.testing.assert_allclose(r['H'],lcdm_E(1/r['a']-1),atol=1e-9)
        np.testing.assert_allclose(r['u'][0],1)
    def test_dust_exact(self):
        r=evolve(Model(),Fluids(baryon=3),[1,0,0],[0,0,0]);np.testing.assert_allclose(r['a'],(1+1.5*r['t'])**(2/3),rtol=1e-9)
    def test_radiation_exact(self):
        r=evolve(Model(),Fluids(radiation=3),[1,0,0],[0,0,0]);np.testing.assert_allclose(r['a'],np.sqrt(1+2*r['t']),rtol=1e-9)
    def test_milne_exact(self):
        r=evolve(Model(),Fluids(k=-1),[1,0,0],[0,0,0]);np.testing.assert_allclose(r['a'],1+r['t'],rtol=1e-9)
    def test_closed_curvature_constraint(self):
        r=evolve(Model(),Fluids(baryon=3,k=.3),[1,0,0],[0,0,0]);self.assertLess(np.max(np.abs(r['C'])),1e-9)
    def test_coupled_conservation(self):
        r=evolve(Model(),Fluids(baryon=.3,cold=.2,radiation=.05,cg=.3,ct=.4),[1.1,.1,.08],[.02,.2,-.03],duration=3,points=5001)
        self.assertLess(np.max(np.abs(r['C'])),2e-9);self.assertLess(np.max(np.abs(r['Q']-r['Q'][0])),2e-8)
        self.assertAlmostEqual(r['rho'][-1]-r['rho'][0],-np.trapezoid(6*r['H']*r['K'],r['t'])-r['exchange_integral'][-1],places=6)
        self.assertAlmostEqual((r['rb']+r['rc'])[-1]-(r['rb']+r['rc'])[0],-np.trapezoid(3*r['H']*(r['rb']+r['rc']),r['t'])+r['exchange_integral'][-1],places=6)
    def test_physical_frame(self):
        r=evolve(Model(),Fluids(baryon=.3,cg=.3,ct=.4),[1.1,.1,.08],[.02,.2,-.03],points=5001)
        numeric=np.gradient(np.log(r['a_phys']),r['t'],edge_order=2)/r['A']
        np.testing.assert_allclose(numeric[1:-1],r['H_phys'][1:-1],atol=1e-8)
    def test_vacuum_no_acceleration(self):
        r=evolve(Model(),Fluids(),[1,0,0],[0,0,0]);np.testing.assert_array_equal(r['H'],0);np.testing.assert_array_equal(r['acc'],0)
    def test_refinement(self):
        args=(Model(),Fluids(baryon=.3,cg=.3,ct=.4),[1.1,.1,.08],[.02,.2,-.03]);ref=evolve(*args,duration=5,rtol=1e-12,atol=1e-14)
        coarse=evolve(*args,duration=5,rtol=1e-5,atol=1e-7);fine=evolve(*args,duration=5,rtol=1e-8,atol=1e-10)
        self.assertLess(np.max(abs(fine['u']-ref['u'])),np.max(abs(coarse['u']-ref['u']))/10)
    def test_oscillating_dust_limit(self):
        _,b=oscillation_benchmark(80.);self.assertLess(b['max_H_relative_error'],.015);self.assertLess(b['max_abs_cycle_w'],.025);self.assertGreater(b['cycles'],10)
        self.assertLess(b['max_constraint'],2e-8)
    def test_distances(self):
        z=1.;d=lcdm_distances(z,Om=1,Or=0);self.assertAlmostEqual(d['DC'],2*(1-1/np.sqrt(2)));self.assertAlmostEqual(d['DL'],4*d['DA'])
        d=lcdm_distances(z,Om=0,Or=0,Ok=1);self.assertAlmostEqual(d['DM'],np.sinh(np.log(2)));self.assertAlmostEqual(d['lookback'],.5)
    def test_invalid_inputs(self):
        for kw in ({'baryon':-1},{'M':0},{'k':float('nan')}):
            with self.assertRaises(ValueError):Fluids(**kw)
        with self.assertRaises(ValueError):evolve(Model(),Fluids(k=1),[1,0,0],[0,0,0])
        with self.assertRaises(ValueError):lcdm_distances(-1)

if __name__=='__main__':unittest.main(verbosity=2)
