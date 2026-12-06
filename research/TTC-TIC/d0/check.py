import json, numpy as np
from d0 import energy_gradient as eg,step
rng=np.random.default_rng(20261206)
errs=[]; shifts=[]; sums=[]; increases=[]; finals=[]; initial=[]; residuals=[]; reductions=[]
for k in range(24):
 n=3+k%6; edges=[(i,j) for i in range(n) for j in range(i+1,n) if j==i+1 or rng.random()<.3]
 p=np.tile([2.,2.,.4,1.,.2],(n,1)); q=rng.normal(size=(3,n)); a,b,c=.3,.4,.5
 E,d=eg(q,edges,p,a,b,c); fd=np.zeros_like(q)
 for ix in np.ndindex(q.shape):
  x=q.copy(); y=q.copy(); x[ix]+=1e-6; y[ix]-=1e-6
  fd[ix]=(eg(x,edges,p,a,b,c)[0]-eg(y,edges,p,a,b,c)[0])/2e-6
 errs.append(float(np.max(np.abs(fd-d))/max(1,np.max(abs(d)))))
 x=q.copy(); x[2]+=1.234; shifts.append(abs(eg(x,edges,p,a,b,c)[0]-E)); sums.append(abs(float(d[2].sum())))
 initial.append(E); inc=0
 for _ in range(200):
  q,F,dt=step(q,edges,p,a,b,c); inc+=F>E+1e-12; E=F
 increases.append(inc); finals.append(E); residuals.append(float(np.linalg.norm(eg(q,edges,p,a,b,c)[1])))
 reductions.append(initial[-1]-E)
assert max(errs)<1e-7 and max(shifts)<1e-10 and max(sums)<1e-10 and sum(increases)==0
# degenerate phases, decoupled phases, fixed amplitude Kuramoto RHS
p=np.tile([2.,2.,.4,1.,.2],(2,1)); edges=[(0,1)]; q=np.array([[0.,1.],[.2,.2],[0.,1.]])
assert np.allclose(eg(q,edges,p,.3,.4,.5)[1][2],0)
q[0]=1.; assert np.allclose(-eg(q,edges,p,.3,.4,.5)[1][2],[.5*np.sin(1),-.5*np.sin(1)])
assert np.allclose(eg(q,edges,p,.3,.4,0)[1][2],0)
# explicit Euler can increase energy
E,d=eg(q,edges,p,.3,.4,.5); euler=eg(q-10*d,edges,p,.3,.4,.5)[0]; assert euler>E
out=dict(seed=20261206,cases=24,steps=4800,gradient_max_relative=max(errs),shift_max_abs=max(shifts),phase_sum_max_abs=max(sums),energy_increases=sum(increases),min_energy_reduction=min(reductions),max_final_gradient=max(residuals),median_final_gradient=float(np.median(residuals)),converged_1e_6=sum(r<1e-6 for r in residuals),explicit_euler_initial=E,explicit_euler_after=euler,degenerate_checks=3,rows=[dict(initial=i,final=f,residual=r) for i,f,r in zip(initial,finals,residuals)])
print(json.dumps(out,indent=2))
