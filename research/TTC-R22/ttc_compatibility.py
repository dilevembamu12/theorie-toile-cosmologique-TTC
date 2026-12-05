"""R22.H: frozen simulated scalar force template, not a self-consistent galaxy fit."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'TTC-R21'))
from ttc_tf import load,baryons,score,G,GN,KPC,HBARC,C

def template():
    rows=json.loads((HERE/'observables-benchmark.json').read_text())['cases']['disk_refined']['rows']
    return np.array(rows[-1]['radius']),np.mean([r['v2_scalar'] for r in rows],axis=0)

def shape(r,L):
    x,y=template(); q=np.asarray(r)/L
    if L<=0 or np.any(q<0) or np.any(q>x[-1]+1e-10):raise ValueError('outside sampled outer domain')
    return np.where(q<x[0],y[0]*(q/x[0])**2,np.interp(q,x,y))

def speed(d,L,V):
    return np.sqrt(np.maximum(0,baryons(d)+V*V*shape(d[:,0],L)))

def fit(groups,L,floor):
    def one(d):
        d=d[:2*len(d)//3]; h=shape(d[:,0],L); b=baryons(d)
        low=max(.001,float(np.sqrt(max(0,np.max(-b/h)))))
        o=minimize_scalar(lambda v:score(d,speed(d,L,v),floor),bounds=(low,1000),method='bounded');return float(o.x),float(o.fun)
    return {k:one(d) for k,d in groups.items()}

def physical(L,V):
    m=HBARC/(L*KPC)/(V/C)
    return dict(m_eV=m,g_eV_minus2=4*np.pi*GN*m*m*(L*KPC/HBARC)**2,scalar_mass_sun=8*V*V*L/G)

def report(groups,L,vs,floor):
    rows={}
    for k,d in groups.items():
        n=2*len(d)//3;p=speed(d,L,vs[k]);rows[k]=dict(V_kms=vs[k],train_chi2=score(d[:n],p[:n],floor),test_chi2=score(d[n:],p[n:],floor),rmse=float(np.sqrt(np.mean((p[n:]-d[n:,1])**2))),**physical(L,vs[k]))
    s=sum(v['test_chi2'] for v in rows.values())/sum(len(d)-2*len(d)//3 for d in groups.values());return dict(L_kpc=L,galaxies=rows,heldout_score=s,rejected=s>4)

def run():
    groups=load();lo=max(d[:,0].max() for d in groups.values())/8;hi=100.;out={}
    for floor in (5.,0.):
        grid=np.geomspace(lo,hi,161);obj=lambda L:sum(v[1] for v in fit(groups,L,floor).values()); vals=[obj(L) for L in grid];j=int(np.argmin(vals)); candidates=[(vals[j],grid[j])]
        if 0<j<len(grid)-1:
            o=minimize_scalar(obj,bounds=(grid[j-1],grid[j+1]),method='bounded');candidates.append((o.fun,o.x))
        L=float(min(candidates)[1]);flex=report(groups,L,{k:v[0] for k,v in fit(groups,L,floor).items()},floor)
        # Strict R21 embedding: fixed m and g imply fixed L and V (eta=1).
        L0=11.653413177686295/np.pi; V0=HBARC/(2e-21*L0*KPC)*C
        strict=report(groups,L0,{k:V0 for k in groups},floor) if L0>=lo else None
        # Common m=2e-21 with scale allowed to vary, still eta=1 and common g.
        def v(L):return HBARC/(2e-21*L*KPC)*C
        def obj2(L):return sum(score(d[:2*len(d)//3],speed(d[:2*len(d)//3],L,v(L)),floor) for d in groups.values())
        j2=int(np.argmin([obj2(x) for x in grid]));L2=float(grid[j2]);common=report(groups,L2,{k:v(L2) for k in groups},floor)
        out[str(floor)]=dict(flexible=flex,fixed_R21=strict,common_mass=common)
    return dict(results=out,domain_min_L=lo,template_times=[6,7,8],observational_validation=False,cosmological_transfer_validated=False)
if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
