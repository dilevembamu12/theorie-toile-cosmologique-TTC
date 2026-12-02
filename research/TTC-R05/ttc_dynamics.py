"""TTC-R05: canonical fields (X,Y,T), periodic 1D and graph relaxation.
Numerical values use a fixed common energy unit, with c=hbar=1.
"""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Model:
    alpha: float = 1.5
    beta: float = 1.0
    coupling: float = 0.5
    v: float = 1.0
    w: float = 0.0

    def __post_init__(self):
        if not np.all(np.isfinite([self.alpha,self.beta,self.coupling,self.v,self.w])) or self.v <= 0:
            raise ValueError('finite parameters and positive v required')

    @property
    def A(self):
        return self.alpha-2*self.coupling**2/self.beta

    def require_stable(self):
        if self.beta <= 0 or self.A <= 0:
            raise ValueError('beta > 0 and alpha*beta > 2*lambda**2 required')

    def potential(self,u):
        d = u[...,0]**2+u[...,1]**2-self.v**2
        z = u[...,2]-self.w
        return self.alpha*d*d/4+self.beta*z*z/2+self.coupling*z*d

    def gradient(self,u):
        d = u[...,0]**2+u[...,1]**2-self.v**2
        z = u[...,2]-self.w
        f = self.alpha*d+2*self.coupling*z
        return np.stack((u[...,0]*f,u[...,1]*f,self.beta*z+self.coupling*d),axis=-1)


def laplacian(u,dx):
    if dx <= 0:
        raise ValueError('positive dx required')
    return (np.roll(u,-1,axis=0)+np.roll(u,1,axis=0)-2*u)/dx**2


def acceleration(u,dx,model):
    return laplacian(u,dx)-model.gradient(u)


def energy(u,p,dx,model):
    diff=(np.roll(u,-1,axis=0)-u)/dx
    return float(dx*(np.sum(p*p+diff*diff)/2+np.sum(model.potential(u))))


def charge(u,p,dx):
    return float(dx*np.sum(u[:,0]*p[:,1]-u[:,1]*p[:,0]))


def verlet(u,p,dx,dt,model):
    half=p+dt*acceleration(u,dx,model)/2
    new=u+dt*half
    return new,half+dt*acceleration(new,dx,model)/2


def simulate(u,p,dx,dt,steps,model):
    if u.ndim != 2 or u.shape[1] != 3 or u.shape != p.shape or len(u)<3:
        raise ValueError('matching (N,3) arrays with N>=3 required')
    if not np.isfinite(dx) or not np.isfinite(dt) or dx<=0 or dt<=0 or steps<0:
        raise ValueError('invalid step size or count')
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(p)):
        raise ValueError('nonfinite initial state')
    u,p=u.copy(),p.copy()
    e=[energy(u,p,dx,model)]; q=[charge(u,p,dx)]
    for _ in range(steps):
        u,p=verlet(u,p,dx,dt,model)
        if not np.all(np.isfinite(u)) or not np.all(np.isfinite(p)):
            raise FloatingPointError('nonfinite trajectory; reduce step or inspect instability')
        e.append(energy(u,p,dx,model)); q.append(charge(u,p,dx))
    return u,p,np.asarray(e),np.asarray(q)


def linear_step_limit(dx,mmax_squared):
    """Sufficient strict dt bound for all stable lattice modes at constant vacuum."""
    if dx <= 0 or mmax_squared < 0:
        raise ValueError('dx > 0 and mmax_squared >= 0 required')
    return 2/np.sqrt(4/dx**2+mmax_squared)


def graph_energy_grad(u,edges,model):
    """Each undirected edge (i,j,w) appears once; parallel edges are additive."""
    e=float(np.sum(model.potential(u)))
    g=model.gradient(u)
    for i,j,w in edges:
        if not 0<=i<len(u) or not 0<=j<len(u) or not np.isfinite(w) or w<0:
            raise ValueError('invalid edge')
        diff=u[i]-u[j]
        e+=float(w*np.dot(diff,diff)/2)
        g[i]+=w*diff; g[j]-=w*diff
    return e,g


def relax(u,edges,model,step=0.2,tol=1e-7,max_iter=5000):
    """Gradient descent with Armijo backtracking; no claim of global optimality."""
    model.require_stable()
    if step<=0 or tol<=0 or max_iter<0 or not np.all(np.isfinite(u)):
        raise ValueError('invalid relaxation input')
    edges=tuple(edges); u=np.array(u,dtype=float,copy=True)
    e,g=graph_energy_grad(u,edges,model); history=[e]
    for it in range(max_iter+1):
        norm=float(np.linalg.norm(g))
        if norm<=tol:
            return u,np.array(history),norm,True
        if it==max_iter:
            break
        eta=step
        for _ in range(60):
            trial=u-eta*g; en,gn=graph_energy_grad(trial,edges,model)
            if np.isfinite(en) and en<=e-1e-4*eta*norm**2:
                u,e,g=trial,en,gn; history.append(e); break
            eta*=0.5
        else:
            return u,np.array(history),norm,False
    return u,np.array(history),norm,False
