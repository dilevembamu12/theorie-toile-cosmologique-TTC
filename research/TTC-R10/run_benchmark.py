import json
import numpy as np
from ttc_energy import homogeneous

runs=[]
for name,initial in [('exact_saddle',[0,0,.5,0,0,0]),('perturbed_saddle',[.001,0,.5,0,0,0])]:
    t,z,rho,w,Q=homogeneous(.3,initial)
    runs.append(dict(case=name,H=.3,rho_initial=float(rho[0]),rho_final=float(rho[-1]),
        max_balance_error=float(np.max(np.abs(rho-rho[0]-z[6]))),
        max_charge_error=float(np.max(np.abs(Q-Q[0]))),
        samples=[dict(t=float(t[i]),X=float(z[0,i]),rho=float(rho[i]),w=float(w[i])) for i in range(0,len(t),40)]))
print(json.dumps(runs,indent=2,allow_nan=False))
