"""TTC-R11: static spherical fields on flat space, with an optional external source.
All numerical inputs use a fixed energy unit. Not a gravitational simulation.
"""
from dataclasses import dataclass
import numpy as np
from scipy.integrate import solve_bvp, simpson


@dataclass(frozen=True)
class Model:
    alpha: float = 1.5
    beta: float = 1.0
    lam: float = 0.5
    v: float = 1.0

    def __post_init__(self):
        if (not np.all(np.isfinite([self.alpha,self.beta,self.lam,self.v]))
                or self.beta <= 0 or self.v <= 0 or self.alpha*self.beta <= 2*self.lam**2):
            raise ValueError('stable canonical domain required')

    @property
    def A(self):
        return self.alpha-2*self.lam**2/self.beta

    def potential(self,g,t):
        D=g*g-self.v*self.v
        return self.beta*(t+self.lam*D/self.beta)**2/2+self.A*D*D/4

    def force(self,g,t):
        D=g*g-self.v*self.v
        return np.array([g*(self.alpha*D+2*self.lam*t),self.beta*t+self.lam*D])

    def hessian(self):
        return np.array([[2*self.alpha*self.v**2,2*self.lam*self.v],[2*self.lam*self.v,self.beta]])

    def mass_matrix(self):
        m2,V=np.linalg.eigh(self.hessian())
        return (V*np.sqrt(m2))@V.T


def compact_source(r,J0=.1,Rs=2.):
    if Rs<=0 or not np.isfinite(J0) or not np.isfinite(Rs):
        raise ValueError('finite source and positive radius required')
    r=np.asarray(r,float)
    return J0*np.maximum(1-(r/Rs)**2,0.)**3


def solve_radial(model=Model(),source=compact_source,R=16.,nodes=160,tol=1e-8,linear=False):
    """Regular centre, approximate linear decaying exterior Robin condition.
    X=v+delta, Y=0, T=w+tau. No radial phase flux. The linear option solves
    the exact linearized system; nonlinear Robin matching is approximate.
    """
    if not np.isfinite(R) or R<=0 or nodes<5 or tol<=0:
        raise ValueError('invalid mesh or tolerance')
    r=np.linspace(0,R,nodes); M=model.mass_matrix()+np.eye(2)/R
    S=np.diag([0.,0.,-2.,-2.])
    def fun(r,y):
        f=model.hessian()@y[:2] if linear else model.force(model.v+y[0],y[1])
        f=f.copy(); f[1]-=source(r)
        return np.vstack((y[2:],f))
    def bc(ya,yb):
        return np.r_[ya[2:],yb[2:]+M@yb[:2]]
    sol=solve_bvp(fun,bc,r,np.zeros((4,len(r))),S=S,tol=tol,max_nodes=30000)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def diagnostics(sol,model,source,points=4001):
    r=np.linspace(0,sol.x[-1],points); y=sol.sol(r); g=model.v+y[0]; t=y[1]
    wt=4*np.pi*r*r
    G=simpson(wt*np.sum(y[2:]**2,axis=0)/2,x=r)
    U=simpson(wt*model.potential(g,t),x=r)
    W=simpson(wt*source(r)*r*y[3],x=r)
    z=r[1:]; f=model.force(g[1:],t[1:]); f[1]-=source(z)
    residual=sol.sol(z,1)[2:]+2*y[2:,1:]/z-f
    return dict(center_gamma=float(g[0]),center_tau=float(t[0]),
        outer_delta=float(np.linalg.norm(y[:2,-1])),
        max_residual=float(np.max(np.abs(residual))),
        gradient_energy=float(G),potential_energy=float(U),virial=float(G+3*U+W),
        nodes=int(len(sol.x)),max_collocation_residual=float(np.max(sol.rms_residuals)))
