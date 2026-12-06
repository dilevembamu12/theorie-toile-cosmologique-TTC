import json, numpy as np
rng=np.random.default_rng(20261210)
rows=[]
for n in (8,16,32):
 for topology in ('path','cycle','complete'):
  edges=np.array([(i,j) for i in range(n) for j in range(i+1,n) if topology=='complete' or j==i+1 or (topology=='cycle' and i==0 and j==n-1)])
  i,j=edges.T; L=np.zeros((n,n)); np.add.at(L,(i,i),1);np.add.at(L,(j,j),1);np.add.at(L,(i,j),-1);np.add.at(L,(j,i),-1)
  for rep in range(4):
   truth=1+.35*np.sin(np.arange(n)*2*np.pi/n+rng.uniform(0,6.28)); locked=np.array([0,n//2]); free=np.setdiff1d(np.arange(n),locked)
   known=rng.choice(free,max(2,n//3),replace=False); obs=np.zeros(n); weight=np.zeros(n);obs[known]=truth[known]+rng.normal(0,.1,len(known));weight[known]=4
   conflict=known[0]; obs[conflict]+= .8; weight[conflict]=.5 # provenance supplied, not inferred
   q0=np.array([rng.uniform(.5,1.5,n),rng.normal(0,.3,n),rng.uniform(-np.pi,np.pi,n)])
   for mode in ('quadratic-exact','quadratic-gradient','D1-no-phase','D1'):
    q=q0.copy(); total=0; violations=0; increases=0; epochs=[]
    for epoch in range(2):
     target=truth.copy(); y=obs.copy()
     if epoch: target=truth+.15*np.cos(np.arange(n)*2*np.pi/n);y[known]+=target[known]-truth[known]
     q[0,locked]=target[locked]
     if epoch: q[0,free]+=.2*np.sin(np.arange(len(free)))
     def calc(q):
      g,t,h=q; dg=g[i]-g[j]; dh=h[i]-h[j]; dt=t[i]-t[j]; z=1-np.cos(dh)
      E=.5*np.dot(weight,(g-y)**2)+.15*np.dot(dg,dg)+.005*np.dot(g-1,g-1)
      d=np.array([weight*(g-y)+.3*(L@g)+.01*(g-1),np.zeros(n),np.zeros(n)])
      if mode.startswith('D1'):
       E+=np.sum(.5*(g*g-1)**2+(t-.2)**2+.4*t*g*g)+.2*np.dot(dt,dt)
       d[0]+=2*g*(g*g-1)+.8*t*g;d[1]=2*(t-.2)+.4*g*g+.4*(L@t)
       if mode=='D1':
        c=.5;w=.5+g[i]**2*g[j]**2;E+=c*np.dot(w,z);s=c*w*np.sin(dh)
        np.add.at(d[0],i,2*c*g[i]*g[j]**2*z);np.add.at(d[0],j,2*c*g[j]*g[i]**2*z);np.add.at(d[2],i,s);np.add.at(d[2],j,-s)
      d[0,locked]=0
      return float(E),d
     if mode=='quadratic-exact':
      A=np.diag(weight+.01)+.3*L; rhs=weight*y+.01; q[0,free]=np.linalg.solve(A[np.ix_(free,free)],rhs[free]-A[np.ix_(free,locked)]@q[0,locked]); total+=1
     else:
      E,d=calc(q);total+=1
      for k in range(150):
       h=1.;norm=np.sum(d*d)
       for _ in range(60):
        x=q-h*d;F,f=calc(x);total+=1
        if F<=E-1e-4*h*norm+1e-14:break
        h*=.5
       else:raise RuntimeError('line search')
       increases+=F>E+1e-12; q,E,d=x,F,f;violations+=int(np.any(q[0,locked]!=target[locked]))
     epochs.append(dict(rmse=float(np.sqrt(np.mean((q[0,free]-target[free])**2))),R=float(abs(np.exp(1j*q[2]).mean())),locked_error=float(max(abs(q[0,locked]-target[locked]))),residual=float(np.linalg.norm(calc(q)[1]))))
    rows.append(dict(n=n,topology=topology,rep=rep,mode=mode,epochs=epochs,calls=total,violations=violations,increases=increases))
summary={}
for m in ('quadratic-exact','quadratic-gradient','D1-no-phase','D1'):
 r=[x for x in rows if x['mode']==m];summary[m]=dict(n=len(r),median_rmse=[float(np.median([x['epochs'][e]['rmse'] for x in r])) for e in range(2)],success=[sum(x['epochs'][e]['rmse']<=.15 for x in r) for e in range(2)],median_R=float(np.median([x['epochs'][1]['R'] for x in r])),calls=sum(x['calls'] for x in r),violations=sum(x['violations'] for x in r),increases=sum(x['increases'] for x in r),max_locked_error=max(x['epochs'][e]['locked_error'] for x in r for e in range(2)))
print(json.dumps(dict(seed=20261210,summary=summary,rows=rows),indent=2))
