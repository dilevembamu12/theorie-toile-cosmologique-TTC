"""R22.F: prescribed static external Plummer/Miyamoto-Nagai potential.
Periodic scalar self-gravity; external potential periodically extended by nearest image.
No live baryons or isolated boundary claim.
"""
import numpy as np
from scipy.fft import fftn,ifftn
from ttc_dynamics import Box
from ttc_multimode import initial,diagnostics
import json

def external(b,M=2.,a=1.5,h=.5):
    if not np.isfinite([M,a,h]).all() or M<0 or a<0 or h<=0:raise ValueError('invalid baryons')
    x=(np.arange(b.n)-b.n//2)*b.dx
    X,Y,Z=np.meshgrid(x,x,x,indexing='ij',sparse=True)
    return -M/np.sqrt(X*X+Y*Y+(a+np.sqrt(Z*Z+h*h))**2)

def measure(b,p,V):
    r=diagnostics(b,p);d=abs(p)**2;x=(np.arange(b.n)-b.n//2)*b.dx
    X,Y,Z=np.meshgrid(x,x,x,indexing='ij',sparse=True)
    r['B']=float(b.dv*np.sum(d*V));r['E_total']=r['E']+r['B'];r['axis_ratio']=float(np.sqrt(2*np.sum(d*Z*Z)/np.sum(d*(X*X+Y*Y))))
    r['central_fraction']=float(b.dv*np.sum(d[b.r2<=4])/r['mass']);return r

def trial(M=2.,a=1.5,h=.5,n=32,dt=.04,T=8.,seed=42):
    if not np.isfinite([T,dt]).all() or min(T,dt)<=0:raise ValueError('invalid time')
    b=Box(n,24,1.);V=external(b,M,a,h);p=initial(b,'eight',seed);steps=int(np.ceil(T/dt));dt=T/steps;kin=np.exp(-.5j*dt*b.k2)
    def kick(p):
        d=abs(p)**2;return np.exp(-.5j*dt*(ifftn(b.inv*fftn(d,workers=2),workers=2).real+d+V))
    rows=[dict(t=0.,**measure(b,p,V))];q=kick(p)
    for i in range(steps):
        p=ifftn(kin*fftn(p*q,workers=2),workers=2);q=kick(p);p*=q
        if (i+1)%max(1,steps//20)==0 or i+1==steps:rows.append(dict(t=(i+1)*dt,**measure(b,p,V)))
    r=rows[0];return dict(M=M,a=a,h=h,n=n,dt=dt,T=T,seed=seed,rows=rows,mass_error=max(abs(x['mass']/r['mass']-1) for x in rows),energy_error=max(abs(x['E_total']-r['E_total'])/max(abs(r['E_total']),1e-15) for x in rows),high_k=max(x['high_k_fraction'] for x in rows),live_baryons_validated=False,halo_validated=False)

if __name__=='__main__':
    cases={}
    for name,params in [('none',(0,0,2)),('sphere',(2,0,2)),('disk',(2,1.5,.5)),('disk_refined',(2,1.5,.5,48,.02)),('disk_seed43',(2,1.5,.5,32,.04,8,43))]:
        cases[name]=trial(*params); print(name,{k:cases[name]['rows'][-1][k] for k in ['rms_radius','axis_ratio','central_fraction']},cases[name]['energy_error'],flush=True)
    with open('baryon-benchmark.json','w') as f:json.dump(dict(cases=cases,live_baryons_validated=False,halo_validated=False),f,indent=2,allow_nan=False)
