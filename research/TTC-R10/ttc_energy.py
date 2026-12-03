"""TTC-R10: pointwise stress tensor and prescribed-background homogeneous dynamics."""
import numpy as np
from scipy.integrate import solve_ivp

ETA = np.diag([-1.,1.,1.,1.])


def stress(p,d,U):
    """p[a]=time derivative, d[a,i]=spatial derivative in orthonormal frame."""
    p,d=np.asarray(p,float),np.asarray(d,float)
    if p.shape!=(3,) or d.shape!=(3,3) or not np.all(np.isfinite(p)) or not np.all(np.isfinite(d)) or not np.isfinite(U):
        raise ValueError('finite three-field state required')
    D=np.column_stack((p,d))
    return D.T@D-ETA*(np.trace(ETA@(D.T@D))/2+U)


def contractions(S,n):
    """WEC, squared causal-flux margin, SEC for a future unit timelike n."""
    n=np.asarray(n,float)
    if n.shape!=(4,) or n[0]<=0 or not np.isclose(n@ETA@n,-1,rtol=0,atol=1e-8):
        raise ValueError('future unit timelike observer required')
    J=-ETA@S@n
    return float(n@S@n),float(-J@ETA@J),float(n@(S-ETA*np.trace(ETA@S)/2)@n)


def potential(u,alpha=1.5,beta=1.,lam=.5,v=1.,w=0.):
    X,Y,T=np.asarray(u,float); D=X*X+Y*Y-v*v; tau=T-w
    A=alpha-2*lam*lam/beta
    return beta*(tau+lam*D/beta)**2/2+A*D*D/4


def gradient(u,alpha=1.5,beta=1.,lam=.5,v=1.,w=0.):
    X,Y,T=np.asarray(u,float); D=X*X+Y*Y-v*v; tau=T-w
    return np.array([X*(alpha*D+2*lam*tau),Y*(alpha*D+2*lam*tau),beta*tau+lam*D])


def eos(K,U):
    if K<0 or U<0 or K+U<=0: raise ValueError('positive density in stable sector required')
    return (K-U)/(K+U)


def homogeneous(H,initial,end=20.):
    """Fixed H, not a solution of Einstein equations. Dimensionless benchmark."""
    def rhs(t,z):
        p=z[3:6]
        return np.r_[p,-3*H*p-gradient(z[:3]),-3*H*np.dot(p,p)]
    z=np.r_[np.asarray(initial,float),0.]
    sol=solve_ivp(rhs,(0,end),z,t_eval=np.linspace(0,end,401),rtol=1e-11,atol=1e-13,method='DOP853')
    if not sol.success: raise RuntimeError(sol.message)
    K=np.sum(sol.y[3:6]**2,axis=0)/2
    U=np.array([potential(u) for u in sol.y[:3].T]); rho=K+U
    w=np.divide(K-U,rho,out=np.full_like(rho,np.nan),where=rho>0)
    Q=np.exp(3*H*sol.t)*(sol.y[0]*sol.y[4]-sol.y[1]*sol.y[3])
    return sol.t,sol.y,rho,w,Q
