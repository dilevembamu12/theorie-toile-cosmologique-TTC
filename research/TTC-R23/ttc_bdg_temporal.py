"""R23.A07.E01: independent time integration of the unprojected tangent flow."""
import numpy as np
from scipy.integrate import solve_ivp
from ttc_spectrum import generator
from ttc_translation import translation_basis

def validate(box,phi,z,times):
    phi=np.asarray(phi)
    z=np.asarray(z)
    t=np.asarray(times,dtype=float)
    if phi.shape!=(box.n,)*3 or not np.isrealobj(phi) or not np.isfinite(phi).all() or np.linalg.norm(phi)==0:
        raise ValueError("invalid real background")
    if z.shape!=(2*phi.size,) or not np.isrealobj(z) or not np.isfinite(z).all() or np.linalg.norm(z)==0:
        raise ValueError("invalid real perturbation")
    if t.ndim!=1 or len(t)<2 or not np.isfinite(t).all() or t[0]!=0 or np.any(np.diff(t)<=0):
        raise ValueError("strictly increasing times from zero required")
    return phi,z.astype(float),t

def integrate(box,phi,mu,z,times,rtol=1e-8):
    phi,z,t=validate(box,phi,z,times)
    if not 0<rtol<1: raise ValueError("invalid tolerance")
    G=generator(box,phi,mu)
    atol=rtol*.01*np.linalg.norm(z)/np.sqrt(z.size)
    sol=solve_ivp(lambda t,y:G@y,(0.,t[-1]),z,method="DOP853",
                  t_eval=t,rtol=rtol,atol=atol)
    return sol.y.T,dict(success=bool(sol.success),message=sol.message,
                        nfev=sol.nfev,times=sol.t.tolist(),rtol=rtol,atol=float(atol))

def probes(box,phi):
    p=phi.ravel().copy();p/=np.linalg.norm(p)
    T=translation_basis(box,phi)
    zero=np.zeros_like(p)
    rng=np.random.default_rng(230701)
    x=rng.normal(size=p.size);x-=p*(p@x);x/=np.linalg.norm(x)
    return dict(phase=np.r_[zero,p],mass_tangent=np.r_[x,zero],
                **{f"translation_basis_{i}":np.r_[v,zero] for i,v in enumerate(T.T)})

def trace(box,phi,z,trajectory):
    p=phi.ravel()/np.linalg.norm(phi)
    T=translation_basis(box,phi)
    z=z/np.linalg.norm(z)
    out=[]
    for y in trajectory:
        n=np.linalg.norm(y);a,b=np.split(y,2)
        amp=float(z@y)
        out.append(dict(norm=float(n),signed_projection=amp,
                        orthogonal_leakage=float(np.linalg.norm(y-amp*z)/max(n,1e-300)),
                        phase_overlap=float(abs(p@b)/max(n,1e-300)),
                        translation_fraction=float(np.linalg.norm(T.T@a)**2/max(n*n,1e-300))))
    return out

def nonlinear_difference(box,phi,mu,z,times,eps=1e-5,dt=.02):
    """Central difference in rotating frame; no normalization or projection."""
    phi,z,t=validate(box,phi,z,times)
    if not np.isfinite(mu) or not np.isfinite(eps) or not np.isfinite(dt) or eps<=0 or dt<=0:
        raise ValueError("invalid integration parameters")
    a,b=np.split(z,2)
    delta=(a+1j*b).reshape(phi.shape)
    plus=phi.astype(complex)+eps*delta
    minus=phi.astype(complex)-eps*delta
    base=phi.astype(complex)
    initial=[box.diagnostics(q) for q in (plus,minus,base)]
    rows=[];states=[];steps=0
    for i,ti in enumerate(t):
        if i:
            count=int(np.ceil((ti-t[i-1])/dt))
            h=(ti-t[i-1])/count
            for _ in range(count):
                plus,minus,base=(box.step(q,h) for q in (plus,minus,base))
            steps+=count
        rotate=np.exp(1j*mu*ti)
        d=rotate*(plus-minus)/(2*eps)
        states.append(np.r_[d.real.ravel(),d.imag.ravel()])
        ds=[box.diagnostics(q) for q in (plus,minus,base)]
        rows.append(dict(time=float(ti),background_drift=float(np.linalg.norm(rotate*base-phi)/np.linalg.norm(phi)),
                         relative_perturbation=float(eps*np.linalg.norm(d)/np.linalg.norm(phi)),
                         mass_errors=[abs(q["mass"]/q0["mass"]-1) for q,q0 in zip(ds,initial)],
                         energy_absolute_errors=[abs(q["E"]-q0["E"]) for q,q0 in zip(ds,initial)]))
    return np.asarray(states),dict(eps=eps,dt_max=dt,steps=steps,diagnostics=rows,
                                   phase_convention="exp(i mu t), no alignment")
