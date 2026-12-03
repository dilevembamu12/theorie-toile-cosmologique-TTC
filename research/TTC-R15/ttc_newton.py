"""TTC-R15: weak static spherical exterior, universal linear scalar coupling.
Natural units; Gstar = 1/(8*pi*Mpl^2); no observational calibration.
"""
import numpy as np


def modes(alpha=1.5,beta=1.,lam=.5,v=1.,Mpl=1.,M=1.,cg=0.,ct=0.,xig=0.,xit=0.):
    pars=np.array([alpha,beta,lam,v,Mpl,M,cg,ct,xig,xit],float)
    if not np.all(np.isfinite(pars)) or min(beta,v,Mpl,M)<=0 or alpha*beta<=2*lam**2:
        raise ValueError('stable vacuum and positive scales required')
    H=np.array([[2*alpha*v*v,2*lam*v],[2*lam*v,beta]])
    f=np.array([2*xig*v/M**2,xit/M]) # grad ln F at vacuum
    b=np.array([cg*v/M**2,ct/M])
    K=np.eye(2)+1.5*Mpl**2*np.outer(f,f)
    L=np.linalg.cholesky(K)
    Z=np.linalg.solve(L,H)
    A=np.linalg.solve(L,Z.T).T
    m2,Q=np.linalg.eigh((A+A.T)/2)
    if np.any(m2<=0): raise ValueError('massive sector must be positive')
    V=np.linalg.solve(L.T,Q)
    q=V.T@(b-f/2)
    return np.sqrt(m2),2*Mpl**2*q*q,V,K,H,q


def kernels(r,m,R=0.):
    """exp(-m*r) times normalized homogeneous-ball Yukawa form factor.
    R=0 is the point source. r>=R, r>0; evaluated without exp(+mR).
    """
    r,m=np.asarray(r,float),np.asarray(m,float)
    if m.ndim!=1 or not np.all(np.isfinite(m)) or np.any(m<0) or not np.isfinite(R) or R<0 or not np.all(np.isfinite(r)) or np.any(r<=0) or np.any(r<R):
        raise ValueError('finite masses and exterior positive radii required')
    x=m*R; z=r[...,None]*m
    out=np.empty_like(z)
    small=x<.1
    y=x[small]
    out[...,small]=np.exp(-z[...,small])*(1+y*y/10+y**4/280+y**6/15120)
    y=x[~small]
    out[...,~small]=1.5*((y-1)*np.exp(-(r[...,None]-R)*m[~small])+(y+1)*np.exp(-(r[...,None]+R)*m[~small]))/y**3
    return out,z


def exterior(r,m,strength,Mpl=1.,mass=1.,R=0.):
    """Physical metric potentials, acceleration, and circular-speed square."""
    strength=np.asarray(strength,float); r=np.asarray(r,float)
    if strength.shape!=np.asarray(m).shape or np.any(strength<0) or not np.all(np.isfinite(strength)) or not np.isfinite(Mpl) or Mpl<=0 or not np.isfinite(mass) or mass<=0:
        raise ValueError('nonnegative strengths and positive mass/scales required')
    E,z=kernels(r,m,R); W=E*strength
    S=np.sum(W,axis=-1); D=np.sum(W*(1+z),axis=-1)
    G=1/(8*np.pi*Mpl*Mpl); base=G*mass/r
    psi=-base*(1+S); phi=-base*(1-S)
    return dict(psi=psi,phi=phi,gamma=(1-S)/(1+S),Gpot=G*(1+S),Gdyn=G*(1+D),
                v2=base*(1+D),acc=base/r*(1+D),lens_sum=-2*base,
                log_v_slope=-.5*(1+np.sum(W*z*z,axis=-1)/(1+D)),S=S,D=D)


def long_range_bound(epsilon,Mpl=1.):
    """Illustrative |gamma-1| tolerance for all modes long range; not a likelihood."""
    if not 0<epsilon<2 or not np.isfinite(Mpl) or Mpl<=0:
        raise ValueError('invalid tolerance or Planck mass')
    S=epsilon/(2-epsilon)
    return S,np.sqrt(S/2)/Mpl
