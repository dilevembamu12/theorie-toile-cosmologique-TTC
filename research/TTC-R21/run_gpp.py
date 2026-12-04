import json
from ttc_gpp import *
from ttc_interactions import scan
s=scan();rows=[diagnostics(solve(e),e) for e in [-.2,0,.2,1,3]]
life={}
for name,d in [('default',s['default']),('repulsive_example',s['examples'][0])]:
    ratio=d['goldstone_width'][0]/np.sqrt(d['m2'][0]);life[name]={'Gamma_over_m':ratio,'years_at_1e-22_eV':lifetime(1e-22,ratio)/31557600,'years_at_2e-21_eV':lifetime(2e-21,ratio)/31557600}
print(json.dumps(dict(rows=rows,baryons=diagnostics(solve(.2,Mb=1),.2,1),refined=diagnostics(solve(1,R=40,nodes=800,tol=1e-9),1),jeans=[dict(cs2=B,k=jeans(2,B,.1)) for B in [-.2,0,.2]],lifetimes=life,gaussian=gaussian_equilibria(1,-.1)),indent=2,allow_nan=False))
