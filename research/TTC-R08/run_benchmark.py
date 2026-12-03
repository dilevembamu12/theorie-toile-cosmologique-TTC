"""Reproduce R08 FLRW balance samples."""
import json
import numpy as np
from ttc_variation import flrw_homogeneous

results=[]
for H in (-.1,0,.1):
    t,rho,Q,W,_=flrw_homogeneous(H)
    results.append(dict(H=H,rho_initial=float(rho[0]),rho_final=float(rho[-1]),
        max_balance_error=float(np.max(np.abs(rho-rho[0]-W))),
        max_charge_error=float(np.max(np.abs(Q-Q[0]))),charge_initial=float(Q[0]),
        samples=[dict(t=float(t[i]),rho=float(rho[i])) for i in range(0,len(t),20)]))
print(json.dumps(results,indent=2))
