"""R23.A: linearization of canonical TTC and periodic R22 GPP."""
import numpy as np

def hessian(u, alpha, beta, lam, v, w):
    x,y,t=u
    f=alpha*(x*x+y*y-v*v)+2*lam*(t-w)
    return np.array([[f+2*alpha*x*x,2*alpha*x*y,2*lam*x],
                     [2*alpha*x*y,f+2*alpha*y*y,2*lam*y],
                     [2*lam*x,2*lam*y,beta]])

def kinetic(box, p):
    return np.fft.ifftn(.5*box.k2*np.fft.fftn(p))

def rotating_rhs(box, p, mu):
    d=abs(p)**2
    return -1j*(kinetic(box,p)+(box.potential(d)+box.eta*d-mu)*p)

def operators(box, phi, mu, a, b):
    """Return (Lplus a, Lminus b) for real background and directions."""
    phi=np.asarray(phi)
    if not all(np.isrealobj(x) and np.shape(x)==(box.n,)*3 and np.isfinite(x).all()
               for x in (phi,a,b)) or not np.isfinite(mu):
        raise ValueError("real finite grid fields required")
    d=phi**2
    q=box.potential(d)+box.eta*d-mu
    return (kinetic(box,a).real+q*a+2*box.eta*d*a+2*phi*box.potential(phi*a),
            kinetic(box,b).real+q*b)

def tangent_rhs(box, phi, mu, a, b):
    lp,lm=operators(box,phi,mu,a,b)
    return lm-1j*lp

def residual(box,phi,mu):
    return rotating_rhs(box,phi,mu)

def omega_squared(k2,c,eta,gravity=True):
    k2=np.asarray(k2,dtype=float)
    if not np.isfinite(k2).all() or np.any(k2<=0):
        raise ValueError("nonzero modes only")
    return k2**2/4+eta*c*c*k2-(c*c if gravity else 0)
