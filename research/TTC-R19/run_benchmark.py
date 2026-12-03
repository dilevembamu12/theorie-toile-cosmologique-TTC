import json
from ttc_growth import *

m=1e6; ai=.05; kj=float(jeans(ai,m)); rows=[]
for k in (30.,100.,300.,500.,800.,1000.,1500.):
    r=growth(k,m); P=relative_power(k,m)
    rows.append(dict(k=k,k_over_initial_jeans=k/kj,final_baryon=float(r['db'][-1]),final_scalar=float(r['ds'][-1]),final_total=float(r['dm'][-1]),power_ratio=float(P[-1]),limits=r['limits']))
physical=[dict(m_eV=m,jeans_Mpc=float(physical_jeans(1,m)),core_Msun=float(core_mass(m,1))) for m in (1e-23,1e-22,1e-21)]
print(json.dumps(dict(parameters=dict(m_over_H0=m,Om=.3,fs=5/6,ai=ai,af=1.),initial_jeans=kj,rows=rows,physical_examples=physical),indent=2,allow_nan=False))
