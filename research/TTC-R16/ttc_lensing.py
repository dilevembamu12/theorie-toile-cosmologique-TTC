"""R16: weak lensing and an exterior canonical scalar stress diagnostic.
Natural units, G explicit. No physical calibration; not a full second-order solution.
"""
import numpy as np
from scipy.integrate import quad


def point_deflection(b, mass, G=1.):
    if b<=0 or mass<0 or G<=0: raise ValueError('invalid lens')
    return 4*G*mass/b


def shapiro(b,zs,zo,mass,G=1.):
    """Coordinate one-way excess time along a straight path, finite endpoints."""
    if b<=0 or min(zs,zo,mass)<0 or G<=0: raise ValueError('invalid geometry')
    return 2*G*mass*(np.arcsinh(zs/b)+np.arcsinh(zo/b))


def einstein_angle(mass,DL,DS,DLS,G=1.):
    if mass<0 or min(DL,DS,DLS,G)<=0: raise ValueError('invalid distances')
    return np.sqrt(4*G*mass*DLS/(DL*DS))


def mass_ratio(r,m,zeta):
    """Linear R15, mass inferred with same tensor G for both probes."""
    m,zeta=np.asarray(m,float),np.asarray(zeta,float)
    if r<=0 or m.shape!=zeta.shape or np.any(m<0) or np.any(zeta<0): raise ValueError('invalid modes')
    x=m*r
    return 1+np.sum(zeta*(1+x)*np.exp(-x))


def shell_mass(r,R,m,Q,Mcore):
    """Exterior u=Q exp(-mr)/r; leading quadratic scalar stress on flat space.
    Mcore is a prescribed interior matching mass at R; no interior solution.
    Returns enclosed metric mass, radial-force mass, half lens-gradient mass, infinity mass.
    """
    r=np.asarray(r,float); m,Q=np.asarray(m,float),np.asarray(Q,float)
    if R<=0 or Mcore<0 or m.shape!=Q.shape or m.ndim!=1 or np.any(m<0) or np.any(r<R) or not np.all(np.isfinite(np.r_[r.ravel(),m,Q,R,Mcore])): raise ValueError('invalid exterior')
    A=2*np.pi*Q*Q
    Minf=Mcore+np.sum(A*np.exp(-2*m*R)*(m+1/R))
    E=A*np.exp(-2*r[...,None]*m)
    enclosed=Minf-np.sum(E*(m+1/r[...,None]),axis=-1)
    dyn=Minf+np.sum(E*m,axis=-1)
    lens=Minf-np.sum(E/(2*r[...,None]),axis=-1)
    return enclosed,dyn,lens,Minf


def stress(r,m,Q):
    m,Q=np.asarray(m,float),np.asarray(Q,float)
    u=Q*np.exp(-m*r)/r; du=-(m+1/r)*u
    K=np.sum(du*du)/2; U=np.sum(m*m*u*u)/2
    return K+U,K-U,-K-U


def shell_deflection(b,R,m,Q,Mcore,G=1.):
    """First-order-in-metric Born bending with quadratic exterior stress only.
    r=b/cos(theta); the ray must stay outside the matching surface.
    """
    if b<R or R<=0 or G<=0: raise ValueError('ray must be exterior')
    def integrand(th):
        c=np.cos(th)
        return float(shell_mass(b/c,R,m,Q,Mcore)[2])*c
    return 4*G/b*quad(integrand,0,np.pi/2,epsabs=1e-11,epsrel=1e-11)[0]
