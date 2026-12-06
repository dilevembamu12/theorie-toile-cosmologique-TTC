import numpy as np,json
from pathlib import Path
rng=np.random.default_rng(20261211)
rows=[]
# Fixed pilot design: two task types, identical observations per policy.
for n in (8,16,32):
 for rep in range(12):
  L=2*np.eye(n)-np.roll(np.eye(n),1,axis=0)-np.roll(np.eye(n),-1,axis=0)
  truth=1+.35*np.sin(np.arange(n)*2*np.pi/n+rng.uniform(0,2*np.pi))
  known=rng.choice(n,n//2,replace=False); w=np.zeros(n);w[known]=4
  y=truth+rng.normal(0,.1,n); A=np.diag(w+.01)+.3*L; rhs=w*y+.01
  g=np.linalg.solve(A,rhs)
  phase=rng.uniform(-np.pi,np.pi,n)
  locked=0; phase-=phase[locked]
  # Genuine periodic scheduling surrogate: target offsets around a common cycle.
  offset=np.arange(n)*2*np.pi/n
  for task in ('reconstruct','cycle'):
   for policy in ('always_off','always_on','selective','classical_router'):
    active=policy=='always_on' or (policy in ('selective','classical_router') and task=='cycle')
    h=phase.copy(); evaluations=0
    if active:
     if policy=='classical_router':
      # Explicitly known offsets and fixed authoritative reference: direct assignment.
      h=offset.copy()
     else:
      # Shifted phase gradient, with fixed reference and positive weights.
      weights=.5+g*g*np.roll(g*g,-1)
      for k in range(200):
       d=h-offset; s=weights*np.sin(d-np.roll(d,-1)); grad=s-np.roll(s,1);grad[locked]=0
       h-=.15*grad/max(1,weights.max());evaluations+=1
    rmse=float(np.sqrt(np.mean((g-truth)**2)))
    phase_error=float(np.sqrt(np.mean(np.angle(np.exp(1j*(h-offset)))**2)))
    success=rmse<=.2 and (task=='reconstruct' or phase_error<=.2)
    rows.append(dict(n=n,rep=rep,task=task,policy=policy,rmse=rmse,phase_error=phase_error,success=bool(success),phase_steps=evaluations,lock_error=float(abs(h[0]))))
summary={}
for policy in ('always_off','always_on','selective','classical_router'):
 r=[x for x in rows if x['policy']==policy];summary[policy]=dict(success=sum(x['success'] for x in r),n=len(r),by_task={t:sum(x['success'] for x in r if x['task']==t) for t in ('reconstruct','cycle')},phase_steps=sum(x['phase_steps'] for x in r),median_cycle_error=float(np.median([x['phase_error'] for x in r if x['task']=='cycle'])),max_lock_error=max(x['lock_error'] for x in r))
out=dict(seed=20261211,summary=summary,rows=rows)
Path(__file__).with_name('selective-results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(summary,indent=2))
