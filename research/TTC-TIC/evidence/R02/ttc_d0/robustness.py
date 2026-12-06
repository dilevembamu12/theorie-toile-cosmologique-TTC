import numpy as np, json
from d0 import energy_gradient as eg,step
rng=np.random.default_rng(20261207)
rows=[]
for n in [4,8]:
 for topology in ['path','cycle','complete']:
  edges=[(i,j) for i in range(n) for j in range(i+1,n) if topology=='complete' or j==i+1 or (topology=='cycle' and i==0 and j==n-1)]
  for c in [0.,.1,.5,2.]:
   for seed in range(2):
    p=np.tile([2.,2.,.4,1.,.2],(n,1)); q=np.array([rng.uniform(.5,1.5,n),rng.normal(0,.3,n),rng.uniform(-np.pi,np.pi,n)])
    E,d=eg(q,edges,p,.3,.4,c); init=E; inc=0
    for k in range(100):
     q,F,h=step(q,edges,p,.3,.4,c); inc+=F>E+1e-12; E=F
    res=float(np.linalg.norm(eg(q,edges,p,.3,.4,c)[1])); order=float(abs(np.exp(1j*q[2]).mean()))
    rows.append(dict(n=n,topology=topology,c=c,rep=seed,initial=init,final=E,increases=inc,residual=res,order=order))
# spectral checks at homogeneous aligned and zero-amplitude stationary states
n=4; edges=[(0,1),(1,2),(2,3),(0,3)]; p=np.tile([2.,2.,.4,1.,.2],(n,1)); g=np.sqrt((2-2*.4*.2)/(2-2*.4**2/2)); t=.2-.4*g*g/2
spectra=[]
for name,q in [('aligned',np.array([np.full(n,g),np.full(n,t),np.zeros(n)])),('zero',np.array([np.zeros(n),np.full(n,.2),np.zeros(n)]))]:
 H=np.zeros((3*n,3*n)); eps=1e-5
 for k in range(3*n):
  u=q.copy();v=q.copy();u.flat[k]+=eps;v.flat[k]-=eps
  H[:,k]=((eg(u,edges,p,.3,.4,.5)[1]-eg(v,edges,p,.3,.4,.5)[1])/(2*eps)).ravel()
 ev=np.linalg.eigvalsh((H+H.T)/2); z=q+rng.normal(0,.01,q.shape); initial=float(np.linalg.norm(eg(z,edges,p,.3,.4,.5)[1]))
 for k in range(100): z,_,_=step(z,edges,p,.3,.4,.5)
 spectra.append(dict(state=name,stationary_residual=float(np.linalg.norm(eg(q,edges,p,.3,.4,.5)[1])),eigenvalues=ev.tolist(),perturbed_initial_residual=initial,perturbed_final_residual=float(np.linalg.norm(eg(z,edges,p,.3,.4,.5)[1])),distance_from_original=float(np.linalg.norm(z-q))))
summary={str(c):dict(count=sum(r['c']==c for r in rows),converged=sum(r['c']==c and r['residual']<1e-6 for r in rows),median_order=float(np.median([r['order'] for r in rows if r['c']==c])),max_residual=max(r['residual'] for r in rows if r['c']==c)) for c in [0.,.1,.5,2.]}
out=dict(seed=20261207,cases=len(rows),steps=100*len(rows),increases=sum(r['increases'] for r in rows),converged=sum(r['residual']<1e-6 for r in rows),summary=summary,spectra=spectra,rows=rows)
print(json.dumps(out,indent=2))
