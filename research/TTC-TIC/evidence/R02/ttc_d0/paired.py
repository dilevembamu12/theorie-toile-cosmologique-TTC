import numpy as np,json,time
from d0 import energy_gradient as eg
rng=np.random.default_rng(20261208)
rows=[]
for n in (4,8,16):
 for typ in ('path','cycle','complete'):
  edges=[(i,j) for i in range(n) for j in range(i+1,n) if typ=='complete' or j==i+1 or (typ=='cycle' and i==0 and j==n-1)]
  p=np.tile([2.,2.,.4,1.,.2],(n,1)); gstar=np.sqrt(1.0); tstar=0.
  for rep in range(1):
   q0=np.array([rng.uniform(.5,1.5,n),rng.normal(0,.3,n),rng.uniform(-np.pi,np.pi,n)])
   for c in (.1,.5,2.):
    for mode in ('D0','fixed'):
     q=q0.copy(); calls=0; first=None; start=time.perf_counter(); inc=0
     def calc(q):
      global calls
      calls+=1
      E,d=eg(q,edges,p,.3,.4,c)
      if mode=='fixed': d[:2]=0
      return E,d
     E,d=calc(q); initial=E
     for k in range(100):
      if abs(np.exp(1j*q[2]).mean())>=.99 and first is None:first=k
      h=1.; norm=np.sum(d*d)
      for _ in range(60):
       z=q-h*d; F,e=calc(z)
       if F<=E-1e-4*h*norm+1e-14:break
       h*=.5
      else: raise RuntimeError('line search')
      inc+=F>E+1e-12;q,E,d=z,F,e
     R=float(abs(np.exp(1j*q[2]).mean()))
     if R>=.99 and first is None:first=100
     rows.append(dict(n=n,topology=typ,rep=rep,c=c,mode=mode,order=R,first99=first,residual=float(np.linalg.norm(d)),calls=calls,seconds=time.perf_counter()-start,increases=inc))
# analytic Hessian at homogeneous aligned equilibrium, compare finite differences
spectra=[]
for n in (4,8,16):
 edges=[(i,i+1) for i in range(n-1)]+[(0,n-1)]; L=np.zeros((n,n))
 for i,j in edges:L[i,i]+=1;L[j,j]+=1;L[i,j]-=1;L[j,i]-=1
 p=np.tile([2.,2.,.4,1.,.2],(n,1)); g=1.;t=0.;q=np.array([np.full(n,g),np.full(n,t),np.zeros(n)])
 I=np.eye(n); Z=np.zeros_like(I);H=np.block([[4*I+.3*L,.8*I,Z],[.8*I,2*I+.4*L,Z],[Z,Z,.5*L]])
 fd=np.empty_like(H)
 for k in range(3*n):
  x=q.copy();y=q.copy();x.flat[k]+=1e-5;y.flat[k]-=1e-5
  fd[:,k]=((eg(x,edges,p,.3,.4,.5)[1]-eg(y,edges,p,.3,.4,.5)[1])/2e-5).ravel()
 ev=np.linalg.eigvalsh(H);spectra.append(dict(n=n,error=float(np.max(abs(fd-H))),min_positive=float(ev[ev>1e-9].min()),max=float(ev.max()),zeros=int(sum(abs(ev)<1e-9))))
print(json.dumps(dict(rows=rows,spectra=spectra),indent=2))
