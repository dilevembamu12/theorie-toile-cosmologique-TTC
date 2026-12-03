import json
import numpy as np
from ttc_newton import modes,exterior,long_range_bound

r=np.array([.1,.5,1.,2.,5.,10.,20.]); out={}
for name,kw in [('G0_minimal',{}),('G0_C04',dict(cg=.2,ct=.3)),('G1',dict(xig=.2,xit=.6)),('G1_cancel',dict(xig=.2,xit=.6,cg=.2,ct=.3))]:
    m,z,V,K,H,q=modes(**kw); d=exterior(r,m,z)
    out[name]=dict(masses=m.tolist(),strengths=z.tolist(),q=q.tolist(),kinetic_eigenvalues=np.linalg.eigvalsh(K).tolist(),samples=[dict(r=float(x),Gpot_ratio=float(d['Gpot'][i]*8*np.pi),Gdyn_ratio=float(d['Gdyn'][i]*8*np.pi),gamma=float(d['gamma'][i]),v_over_newton=float(np.sqrt(1+d['D'][i])),log_v_slope=float(d['log_v_slope'][i])) for i,x in enumerate(r)])
S,q=long_range_bound(2.5e-5);out['illustrative_long_range_bound']={'epsilon':2.5e-5,'S_max':S,'Mpl_q_norm_max':q}
print(json.dumps(out,indent=2,allow_nan=False))
