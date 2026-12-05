"""R22.G: periodic force diagnostics and projected scalar mass proxies."""
import json
from pathlib import Path
import numpy as np
from scipy.fft import fftn,ifftn
from scipy.interpolate import RegularGridInterpolator
from ttc_dynamics import Box
from ttc_multimode import initial
from ttc_baryons import external

RADII=np.array([1.,2.,3.,4.,5.,6.,8.])
def observables(b,p,M=0.,a=0.,h=2.,radii=RADII):
    r=np.asarray(radii,float)
    if r.ndim!=1 or not len(r) or not np.isfinite(r).all() or np.any(r<=0) or np.any(r>=b.L/2) or np.any(np.diff(r)<=0):raise ValueError('ordered interior radii required')
    if p.shape!=(b.n,)*3 or not np.isfinite(p).all():raise ValueError('invalid field')
    external(b,M,a,h) # validate
    d=abs(p)**2; x=(np.arange(b.n)-b.n//2)*b.dx
    k=2*np.pi*np.fft.fftfreq(b.n,b.dx); F=b.inv*fftn(d) if b.gravity else np.zeros_like(d)
    gx=ifftn(1j*k[:,None,None]*F).real;gy=ifftn(1j*k[None,:,None]*F).real
    theta=np.linspace(0,2*np.pi,256,endpoint=False); c=np.cos(theta);s=np.sin(theta)
    pts=np.stack(np.broadcast_arrays(r[:,None]*c,r[:,None]*s,np.zeros((len(r),len(c)))),axis=-1)
    g=RegularGridInterpolator((x,x,x),gx)(pts)*c+RegularGridInterpolator((x,x,x),gy)(pts)*s
    vb=M*r*r/(r*r+(a+h)**2)**1.5
    v2=r[:,None]*g+vb[:,None]
    # Positive mass projection along z; smooth subpixel aperture quadrature.
    surf=d.sum(axis=2)*b.dv; rr=[]
    for R in r:
        f=np.zeros_like(surf)
        for u in (np.arange(8)+.5)/8-.5:
            for v in (np.arange(8)+.5)/8-.5:
                f+=((x[:,None]+u*b.dx)**2+(x[None,:]+v*b.dx)**2<=R*R)/64
        rr.append(float(np.sum(surf*f)))
    mp=np.array(rr); contrast=mp-b.mass(p)*np.pi*r*r/b.L**2
    return dict(radius=r.tolist(),v2_scalar=(r*g.mean(axis=1)).tolist(),v2_baryon=vb.tolist(),v2_total=v2.mean(axis=1).tolist(),v2_azimuth_std=v2.std(axis=1).tolist(),negative_force_fraction=(v2<0).mean(axis=1).tolist(),projected_mass=mp.tolist(),projected_contrast_mass=contrast.tolist(),c2_alpha_scalar_proxy=(4*mp/r).tolist(),c2_alpha_contrast_proxy=(4*contrast/r).tolist())

def trial(n=32,dt=.04,M=2.,a=1.5,h=.5,seed=42,T=8.):
    b=Box(n,24,1.); V=external(b,M,a,h);p=initial(b,'eight',seed);steps=int(np.ceil(T/dt));dt=T/steps;kin=np.exp(-.5j*dt*b.k2)
    def kick(p):
        d=abs(p)**2;return np.exp(-.5j*dt*(ifftn(b.inv*fftn(d,workers=2),workers=2).real+d+V))
    q=kick(p); rows=[]
    for i in range(steps):
        p=ifftn(kin*fftn(p*q,workers=2),workers=2);q=kick(p);p*=q
        if i+1 in {round(steps*f) for f in (.75,.875,1.)}:rows.append(dict(t=(i+1)*dt,**observables(b,p,M,a,h)))
    return dict(n=n,dt=dt,M=M,a=a,h=h,seed=seed,T=T,mass=b.mass(p),rows=rows)

if __name__=='__main__':
    cases={}
    for name,params in [('none',(32,.04,0,0,2)),('disk',(32,.04,2,1.5,.5)),('disk_refined',(48,.02,2,1.5,.5))]:
        cases[name]=trial(*params);print(name,cases[name]['rows'][-1]['v2_total'],flush=True)
    Path('observables-benchmark.json').write_text(json.dumps(dict(cases=cases,isolated_lensing_validated=False,circular_orbits_validated=False,observational_validation=False),indent=2,allow_nan=False)+'\n')
