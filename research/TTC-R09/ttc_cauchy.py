"""TTC-R09: fixed-background ADM and linear causal propagation checks."""
import numpy as np


def adm(lapse, shift, h):
    """Return inverse spacetime metric, spatial inverse, sqrt(det h)."""
    shift, h = np.asarray(shift, float), np.asarray(h, float)
    if h.ndim != 2 or h.shape[0] != h.shape[1] or shift.shape != (len(h),):
        raise ValueError('incompatible ADM dimensions')
    if not np.isfinite(lapse) or lapse <= 0 or not np.all(np.isfinite(h)) or not np.all(np.isfinite(shift)):
        raise ValueError('finite coefficients and positive lapse required')
    if not np.allclose(h, h.T, rtol=0, atol=1e-14):
        raise ValueError('spatial metric must be symmetric')
    try:
        np.linalg.cholesky(h)
    except np.linalg.LinAlgError as exc:
        raise ValueError('spatial metric must be positive definite') from exc
    hi = np.linalg.inv(h)
    gi = np.block([[np.array([[-1/lapse**2]]), shift[None,:]/lapse**2],
                   [shift[:,None]/lapse**2, hi-np.outer(shift,shift)/lapse**2]])
    return gi, hi, np.sqrt(np.linalg.det(h))


def hamiltonian(lapse, shift, h, pi, d, U=0.):
    """One field, local Hamiltonian density; d is spatial covector."""
    _, hi, sh = adm(lapse, shift, h)
    d = np.asarray(d, float)
    rho = .5*(pi/sh)**2 + .5*d@hi@d + U
    return float(lapse*sh*rho + pi*np.dot(shift,d)), float(rho)


def canonical_momentum(lapse, shift, h, velocity, d):
    _, _, sh = adm(lapse,shift,h)
    return sh/lapse*(velocity-np.dot(shift,d))


def coordinate_velocity(lapse, shift, h, pi, d):
    _, _, sh = adm(lapse,shift,h)
    return lapse*pi/sh+np.dot(shift,d)


def characteristics(lapse, shift, h, k):
    """Physical frequencies for exp(i(k.x-omega*t)), no lower-order mass."""
    _, hi, _ = adm(lapse,shift,h)
    k=np.asarray(k,float)
    c=lapse*np.sqrt(k@hi@k); advection=-np.dot(shift,k)
    return np.array([advection-c,advection+c])


def principal_system(lapse, shift, h, k):
    """A(k) for d_t(p,d_i)=A^i d_i(p,d_j)+lower terms.
    Uses curl-free gradient constraint to write d_i equation in advective form.
    Positive symmetrizer S=diag(1,h^ij). Coordinate speeds are -eig(A).
    """
    _, hi, _ = adm(lapse,shift,h)
    k=np.asarray(k,float); n=len(k)
    A=np.eye(n+1)*np.dot(shift,k)
    A[0,1:]=lapse*(hi@k); A[1:,0]=lapse*k
    S=np.zeros_like(A); S[0,0]=1; S[1:,1:]=hi
    return A,S


def linear_mode(x,t,k,m2,lapse=1.,shift=0.,h=1.):
    """Exact real travelling solution of a linear scalar mode, constant ADM."""
    adm(lapse,[shift],[[h]])
    rad=k*k/h+m2
    if rad < 0:
        raise ValueError('oscillatory mode required')
    omega=-shift*k+lapse*np.sqrt(rad)
    return np.cos(k*np.asarray(x)-omega*t), omega


def bump(x):
    """Compactly supported smooth data on [-1,1]."""
    x=np.asarray(x,float); out=np.zeros_like(x); mask=np.abs(x)<1
    out[mask]=np.exp(-1/(1-x[mask]**2))
    return out


def exact_massless(x,t,lapse=1.,shift=0.,h=1.):
    """D'Alembert solution in 1D with initial normal velocity zero."""
    adm(lapse,[shift],[[h]])
    c=lapse/np.sqrt(h); y=np.asarray(x)+shift*t
    return (bump(y-c*t)+bump(y+c*t))/2


def leapfrog_massless(u,dx,dt,steps):
    """Periodic massless wave, zero initial velocity, second-order scheme."""
    u=np.array(u,float,copy=True)
    if not np.isfinite(dx) or not np.isfinite(dt) or dx<=0 or not 0<dt<=dx or steps<0 or steps!=int(steps) or u.ndim!=1 or len(u)<3:
        raise ValueError('require valid grid and 0 < dt <= dx')
    def lap(v): return np.roll(v,1)+np.roll(v,-1)-2*v
    if steps==0: return u
    old=u; current=u+.5*(dt/dx)**2*lap(u)
    for _ in range(1,steps):
        old,current=current,2*current-old+(dt/dx)**2*lap(current)
    return current
