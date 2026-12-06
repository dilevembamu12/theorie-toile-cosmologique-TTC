import numpy as np,json
from pathlib import Path

def wrap(x): return np.angle(np.exp(1j*x))
def components(n,i,j):
 a=[[] for _ in range(n)]
 for u,v in zip(i,j): a[u].append(v);a[v].append(u)
 seen=set();out=[]
 for u in range(n):
  if u in seen:continue
  stack=[u];seen.add(u);c=[]
  while stack:
   v=stack.pop();c.append(v)
   for z in a[v]:
    if z not in seen:seen.add(z);stack.append(z)
  out.append(np.array(sorted(c)))
 return out

def spectral(n,i,j,y,w,comps):
 H=np.zeros((n,n),complex);H[i,j]=w*np.exp(1j*y);H+=H.conj().T
 h=np.zeros(n)
 for c in comps:
  M=H[np.ix_(c,c)];d=np.maximum(abs(M).sum(1),1e-12);z=np.linalg.eigh(M/np.sqrt(d[:,None]*d[None,:]))[1][:,-1];h[c]=wrap(np.angle(z)-np.angle(z[0]))
 return h

def cycle_score(n,i,j,y):
 M=np.full((n,n),np.nan);M[i,j]=y;M[j,i]=-y
 s=[];counts=[]
 for u,v,z in zip(i,j,y):
  k=np.isfinite(M[u])&np.isfinite(M[:,v]);r=abs(wrap(M[u,k]+M[k,v]-z));counts.append(len(r));s.append(np.median(r) if len(r) else 0.)
 return np.array(s),np.array(counts)

def solve(h,i,j,y,w,floor,comps,prior=None):
 h=h.copy();n=len(h);deg=np.bincount(np.r_[i,j],weights=np.r_[w,w],minlength=n);step=.35/max(1,deg.max()+.2);anchors=[c[0] for c in comps]
 for _ in range(150):
  r=wrap(h[i]-h[j]-y);s=w*(floor+(1-floor)/(1+(r/.35)**2))*np.sin(r);grad=np.bincount(i,weights=s,minlength=n)-np.bincount(j,weights=s,minlength=n)
  if prior is not None:grad+=.2*np.sin(h-prior)
  grad[anchors]=0;h=wrap(h-step*grad)
 return h

def run():
 rng=np.random.default_rng(20261213);rows=[];checks=[]
 for n in (12,24):
  for p in (.0,.2,.5):
   for rep in range(12):
    truth=wrap(rng.uniform(-np.pi,np.pi,n));truth=wrap(truth-truth[0]);prev={}
    for epoch in range(2):
     if epoch:truth=wrap(truth+rng.normal(0,.15,n));truth=wrap(truth-truth[0])
     split=epoch==1 and rep%3==0
     edges=[(i,j) for i in range(n) for j in range(i+1,n) if (not split or (i<n//2)==(j<n//2)) and (j==i+1 or rng.random()<.35)]
     i,j=np.array(edges).T;bad=rng.random(len(i))<p;trusted=(rng.random(len(i))<.2);bad[trusted]=False
     y=wrap(truth[i]-truth[j]+rng.normal(0,.08,len(i))+bad*rng.uniform(-np.pi,np.pi,len(i)))
     comps=components(n,i,j);score,count=cycle_score(n,i,j,y);rho=np.where(count>0,1/(1+(score/.6)**2),1.);rho[trusted]=1.
     w=np.where(trusted,4.,1.);h=spectral(n,i,j,y,w,comps); floor=np.where(trusted,.1,0.)
     for mode in ('robust','cycle_robust','d2','robust_temporal','d2_temporal'):
      ww=w if mode.startswith('robust') else w*rho;ff=floor if mode.startswith('d2') else 0.
      init=h.copy();prior=None
      if mode.endswith('_temporal') and epoch and not split:prior=prev[mode];init=prior.copy()
      z=solve(init,i,j,y,ww,ff,comps,prior);prev[mode]=z.copy()
      c=comps[0];err=float(np.sqrt(np.mean(wrap(z[c]-truth[c])**2)))
      rows.append(dict(n=n,p=p,rep=rep,epoch=epoch,mode=mode,rmse=err,coverage=len(c)/n,components=len(comps),lock=float(abs(z[0])),split=split))
     checks.append(dict(triangles_supported=int(sum(count>0)),edges=len(i),split=split,components=len(comps)))
 summary={}
 for mode in ('robust','cycle_robust','d2','robust_temporal','d2_temporal'):
  r=[x for x in rows if x['mode']==mode];summary[mode]=dict(median=float(np.median([x['rmse'] for x in r])),success=sum(x['rmse']<=.2 for x in r),full_success=sum(x['rmse']<=.2 and x['coverage']==1 for x in r),count=len(r),max_lock=max(x['lock'] for x in r),by_p={str(p):float(np.median([x['rmse'] for x in r if x['p']==p])) for p in (0.,.2,.5)},epoch2=float(np.median([x['rmse'] for x in r if x['epoch']==1 and not x['split']])))
 out=dict(seed=20261213,summary=summary,rows=rows,checks=checks);Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2));print('disconnected',sum(c['components']>1 for c in checks),'triangle coverage',sum(c['triangles_supported'] for c in checks)/sum(c['edges'] for c in checks))
if __name__=='__main__':run()
