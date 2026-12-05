"""Finite-time periodic GPP perturbation experiment; not a spectral proof."""
import numpy as np
from ttc_dynamics import Box

def normalize(b,p,M):
    return p*np.sqrt(M/b.mass(p))

def residual(b,p):
    h=np.fft.ifftn(.5*b.k2*np.fft.fftn(p))+(b.potential(abs(p)**2)+b.eta*abs(p)**2)*p
    mu=np.vdot(p,h).real/np.vdot(p,p).real
    return float(np.linalg.norm(h-mu*p)/np.linalg.norm(p)),float(mu)

def stationary(b,M,steps=500,dt=.08):
    p=b.gaussian(M,2.)
    k=np.exp(-.5*dt*b.k2)
    for _ in range(steps):
        d=abs(p)**2; p=normalize(b,p*np.exp(-.5*dt*(b.potential(d)+b.eta*d)),M)
        p=normalize(b,np.fft.ifftn(k*np.fft.fftn(p)),M)
        d=abs(p)**2;p=normalize(b,p*np.exp(-.5*dt*(b.potential(d)+b.eta*d)),M)
    return p

def perturb(b,p,kind,eps=.1):
    x=(np.arange(b.n)-b.n//2)*b.dx
    X,Y,Z=np.meshgrid(x,x,x,indexing='ij',sparse=True)
    if kind=='control':return p.copy()
    if kind=='radial':f=(b.r2-4)/(b.r2+4)
    elif kind=='quadrupole':f=(X*X-Y*Y)/(b.r2+4)
    else:raise ValueError('unknown perturbation')
    return normalize(b,p*(1+eps*f),b.mass(p))

def observe(b,p,ref):
    d=abs(p)**2; d0=abs(ref)**2
    x=(np.arange(b.n)-b.n//2)*b.dx
    Q=np.sum(d*(x[:,None,None]**2-x[None,:,None]**2))/np.sum(d*b.r2)
    return dict(**b.diagnostics(p),density_distance=float(np.linalg.norm(d-d0)/np.linalg.norm(d0)),quadrupole=float(Q))

def trial(b,p,kind,T=8.,dt=.04):
    q=perturb(b,p,kind);rows=[dict(t=0.,**observe(b,q,p))];steps=round(T/dt)
    for i in range(steps):
        q=b.step(q,T/steps)
        if (i+1)%max(1,steps//8)==0 or i+1==steps:rows.append(dict(t=(i+1)*T/steps,**observe(b,q,p)))
    return dict(kind=kind,rows=rows,max_mass_error=max(abs(r['mass']/rows[0]['mass']-1) for r in rows),max_energy_error=max(abs(r['E']-rows[0]['E'])/max(abs(rows[0]['E']),1e-12) for r in rows))

def run():
    out=[]
    for eta,M in [(-.2,1.7553105945),(0.,2.0622374647),(1.,4.8376647319)]:
        b=Box(24,20,eta);p=stationary(b,M);r,mu=residual(b,p)
        out.append(dict(eta=eta,M=M,residual=r,mu=mu,trials=[trial(b,p,k) for k in ['control','radial','quadrupole']]))
    b=Box(24,20,0);p=stationary(b,2.0622374647);a=trial(b,p,'radial',4,.04);c=trial(b,p,'radial',4,.02)
    return dict(cases=out,temporal_check=dict(coarse=a['rows'][-1],fine=c['rows'][-1]),spectral_stability_validated=False,halo_formation_validated=False)
