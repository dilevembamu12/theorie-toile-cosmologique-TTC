import json
from ttc_lensing import *
R=1.; m=[.3,1.]; Q=[.2,.1]; Mcore=1.; G=.001
rows=[]
for b in (1.,2.,4.,8.,16.):
    M,D,L,I=shell_mass(b,R,m,Q,Mcore)
    alpha=shell_deflection(b,R,m,Q,Mcore,G)
    rows.append(dict(b=b,M_enclosed=float(M),M_metric_dyn=float(D),M_lens_local=float(L),M_infinity=float(I),alpha=float(alpha),M_lens_projected=float(alpha*b/(4*G)),alpha_over_point_total=float(alpha/point_deflection(b,I,G))))
print(json.dumps(dict(R=R,m=m,Q=Q,Mcore=Mcore,G=G,rows=rows),indent=2))
