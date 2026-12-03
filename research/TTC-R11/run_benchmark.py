import json
import numpy as np
from ttc_radial import *

m=Model(); results=[]
for J0 in (0.,.01,.1,.3):
    j=lambda r:compact_source(r,J0)
    sol=solve_radial(m,j,R=20)
    result=diagnostics(sol,m,j)
    result.update(J0=J0,R=20,Rs=2,samples=[dict(r=r,gamma=float(m.v+sol.sol(r)[0]),tau=float(sol.sol(r)[1])) for r in (0,1,2,3,4,6,8,12,16,20)])
    results.append(result)
print(json.dumps(results,indent=2,allow_nan=False))
