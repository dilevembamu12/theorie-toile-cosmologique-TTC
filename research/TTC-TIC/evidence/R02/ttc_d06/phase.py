import numpy as np, json
from pathlib import Path
# Fixed pilot settings, no tuning on evaluation draws.
def wrap(x): return np.angle(np.exp(1j*x))
def spectral(n,i,j,y,w):
 H=np.zeros((n,n),complex); np.add.at(H,(i,j),w*np.exp(1j*y)); H+=H.conj().T
 d=np.maximum(np.sum(abs(H),axis=1),1e-12); H/=np.sqrt(d[:,None]*d[None,:]); z=np.linalg.eigh(H)[1][:,-1]; h=np.angle(z); return wrap(h-h[0])
def solve(h,i,j,y,w,prior,adaptive):
 h=h.copy(); n=len(h); deg=np.bincount(np.r_[i,j],weights=np.r_[w,w],minlength=n); step=.4/max(deg.max(),1)
 for k in range(150):
  r=wrap(h[i]-h[j]-y); weights=w if not adaptive else w*(.1+.9/(1+(r/.35)**2))
  s=weights*np.sin(r); grad=np.bincount(i,weights=s,minlength=n)-np.bincount(j,weights=s,minlength=n); grad[0]=0; h=wrap(h-step*grad)
 return h
rng=np.random.default_rng(20261212); rows=[]
for n in (8,16,32):
 for noise in (0.,.2,.5):
  for rep in range(12):
   truth=rng.uniform(-np.pi,np.pi,n); truth=wrap(truth-truth[0]); prev=None
   for epoch in range(2):
    if epoch: truth=wrap(truth+rng.normal(0,.2,n));truth=wrap(truth-truth[0])
    edges=[(i,j) for i in range(n) for j in range(i+1,n) if j==i+1 or (i==0 and j==n-1) or rng.random()<.25]
    i,j=np.array(edges).T; bad=rng.random(len(i))<noise; y=wrap(truth[i]-truth[j]+rng.normal(0,.1,len(i))+bad*rng.uniform(-np.pi,np.pi,len(i))); w=np.ones(len(i)); h=spectral(n,i,j,y,w)
    for mode in ('spectral','fixed','robust','floor_robust'):
     if mode=='spectral': z=h
     elif mode=='fixed': z=solve(h,i,j,y,w,None,False)
     else:
      # Classical Cauchy reweighting vs same with positive floor.
      z=h.copy(); deg=np.bincount(np.r_[i,j],minlength=n); step=.4/deg.max()
      for k in range(150):
       r=wrap(z[i]-z[j]-y); f=.1 if mode=='floor_robust' else 0.; s=(f+(1-f)/(1+(r/.35)**2))*np.sin(r); grad=np.bincount(i,weights=s,minlength=n)-np.bincount(j,weights=s,minlength=n);grad[0]=0;z=wrap(z-step*grad)
     err=float(np.sqrt(np.mean(wrap(z-truth)**2)));rows.append(dict(n=n,noise=noise,rep=rep,epoch=epoch,mode=mode,rmse=err,lock=float(abs(z[0]))))
summary={}
for mode in ('spectral','fixed','robust','floor_robust'):
 r=[x for x in rows if x['mode']==mode];summary[mode]={'median':float(np.median([x['rmse'] for x in r])),'success':sum(x['rmse']<=.2 for x in r),'count':len(r),'max_lock':max(x['lock'] for x in r),'by_noise':{str(p):float(np.median([x['rmse'] for x in r if x['noise']==p])) for p in (0.,.2,.5)}}
out=dict(seed=20261212,summary=summary,rows=rows);Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2))
