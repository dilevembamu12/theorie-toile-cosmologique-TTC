import json
import numpy as np
from ttc_selfgrav import solve_ground,diagnostics,profile,projected_mass,dilation_energy
s=solve_ground(); d=diagnostics(s); fine=solve_ground(R=36,nodes=500,tol=1e-10)
r=np.linspace(0,12,500)
rows=[]
for x in (.5,1,2,3,4,5,8,10,20,30):
    p,V,M,v2=profile(s,x); P=projected_mass(s,x)
    rows.append(dict(r=x,psi=float(p),rho=float(p*p/(4*np.pi)),potential=float(V),mass=float(M),v=float(np.sqrt(v2)),projected_mass=P))
a=.01
print(json.dumps(dict(base=d,refinement=dict(max_field_difference=float(np.max(np.abs(s.sol(r)-fine.sol(r)))),mu_difference=float(abs(s.p[0]-fine.p[0])),fine_nodes=int(len(fine.x))),weak_scale=dict(scale=a,mu=a*a*d['mu'],mass=a*d['mass'],half_mass_radius=d['half_mass_radius']/a,peak_radius=d['peak_radius']/a,peak_velocity=a*d['peak_velocity'],max_abs_potential=a*a*abs(float(s.sol(0)[2]))),dilation=[dict(a=x,E=dilation_energy(d['kinetic'],d['binding'],x)) for x in (.5,.75,1,1.25,1.5)],rows=rows),indent=2,allow_nan=False))
