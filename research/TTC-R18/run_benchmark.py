import json
from ttc_cosmology import *

reference=[dict(z=z,E=float(lcdm_E(z)),**lcdm_distances(z)) for z in (0,.5,1,2,3,5)]
oscillators=[]
for m in (40.,80.,160.):
    r,d=oscillation_benchmark(m,points=10001)
    d['samples']=[dict(t=float(r['t'][i]),a=float(r['a'][i]),H=float(r['H'][i]),H_reference=float(lcdm_E(1/r['a'][i]-1)),comoving_density=float((r['rho']*r['a']**3)[i])) for i in range(0,10001,2000)]
    oscillators.append(d)
model=Model(); fluids=Fluids(baryon=.3,cold=.2,radiation=.05,cg=.3,ct=.4)
r=evolve(model,fluids,[1.1,.1,.08],[.02,.2,-.03],duration=3,points=5001)
coupled=dict(max_constraint=float(np.max(abs(r['C']))),max_charge_error=float(np.max(abs(r['Q']-r['Q'][0]))),scalar_balance_error=float(abs(r['rho'][-1]-r['rho'][0]+np.trapezoid(6*r['H']*r['K'],r['t'])+r['exchange_integral'][-1])),dust_balance_error=float(abs((r['rb']+r['rc'])[-1]-(r['rb']+r['rc'])[0]+np.trapezoid(3*r['H']*(r['rb']+r['rc']),r['t'])-r['exchange_integral'][-1])),A_initial=float(r['A'][0]),A_final=float(r['A'][-1]),H_final=float(r['H'][-1]),H_phys_final=float(r['H_phys'][-1]))
print(json.dumps(dict(reference_parameters=dict(Om=.3,Ob=.05,Oc=.25,Or=.00009,Ol=.69991,Ok=0,H0=1),reference_distances=reference,oscillators=oscillators,coupled=coupled),indent=2,allow_nan=False))
