import json
import numpy as np
from ttc_gravity import Model, flrw, frame_metric, effective_masses

r=flrw(Model(),[1.1,.1,.08],[.02,.2,-.03],end=10)
ref=flrw(Model(),[1.1,.1,.08],[.02,.2,-.03],end=10,rtol=1e-12,atol=1e-14)
result=dict(parameters=vars(Model()),initial_u=r['u'][:,0].tolist(),initial_p=r['p'][:,0].tolist(),H0=float(r['H'][0]),H_final=float(r['H'][-1]),a_final=float(r['a'][-1]),rho_initial=float(r['rho'][0]),rho_final=float(r['rho'][-1]),max_constraint_error=float(np.max(np.abs(r['C']))),max_charge_error=float(np.max(np.abs(r['Q']-r['Q'][0]))),max_field_refinement_error=float(np.max(np.abs(r['u']-ref['u']))),samples=[{k:float(r[k][i]) for k in ('t','a','H','rho','acc')} for i in range(0,401,40)])
K=frame_metric(1,[.4,0,.6],1)
result['nonminimal_example']={'kinetic_eigenvalues':np.linalg.eigvalsh(K).tolist(),'mass_squared':effective_masses(Model().hessian_vacuum(),K).tolist()}
print(json.dumps(result,indent=2,allow_nan=False))
