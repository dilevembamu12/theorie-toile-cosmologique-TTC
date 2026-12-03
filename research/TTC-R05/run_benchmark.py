"""Deterministic numerical evidence for TTC-R05 (run from this folder)."""
import json
import numpy as np
from ttc_dynamics import *
from test_dynamics import state

m=Model(); u,p,dx=state(); _,_,e,q=simulate(u,p,dx,.01,2000,m)
ref=simulate(u,p,dx,.04/32,1280,m)[0]
time_errors=[float(np.linalg.norm(simulate(u,p,dx,h,round(1.6/h),m)[0]-ref)) for h in (.04,.02,.01)]
space_errors=[]
for n in (32,64,128):
    x=2*np.pi*np.arange(n)/n; f=np.sin(3*x)
    space_errors.append(float(np.max(np.abs(laplacian(f,2*np.pi/n)+9*f))))
u,_,_=state(16); edges=[(i,(i+1)%16,1.) for i in range(16)]
_,history,res,ok=relax(u,edges,m,step=1.,tol=1e-7)
print(json.dumps({'energy_initial':float(e[0]),'max_relative_energy_error':float(np.max(np.abs(e-e[0]))/e[0]),'charge_initial':float(q[0]),'max_absolute_charge_error':float(np.max(np.abs(q-q[0]))),'time_errors':time_errors,'time_ratios':[a/b for a,b in zip(time_errors,time_errors[1:])],'space_errors':space_errors,'space_ratios':[a/b for a,b in zip(space_errors,space_errors[1:])],'relaxation':{'iterations':len(history)-1,'energy_initial':float(history[0]),'energy_final':float(history[-1]),'gradient_norm':res,'stationary':ok}},indent=2))
