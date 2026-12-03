"""TTC-R08: classical scalar variations on prescribed Lorentzian metrics."""
import sympy as s
import numpy as np
from scipy.integrate import solve_ivp


def dalembert(f, coords, metric, volume=None):
    """Local chart; caller supplies a valid nondegenerate Lorentzian metric.
    Optional volume is sqrt(-det g) on the chosen chart (e.g. r^2 sin theta).
    """
    inv = metric.inv()
    vol = s.sqrt(-metric.det()) if volume is None else volume
    return s.simplify(sum(s.diff(vol*inv[i,j]*s.diff(f,coords[j]),coords[i])
                          for i in range(len(coords)) for j in range(len(coords)))/vol)


def euler_density(density, f, coords):
    return s.diff(density,f)-sum(s.diff(s.diff(density,s.diff(f,x)),x) for x in coords)


def kinetic(f, coords, inv):
    return sum(inv[i,j]*s.diff(f,coords[i])*s.diff(f,coords[j])
               for i in range(len(coords)) for j in range(len(coords)))


def potential(X,Y,T,alpha,beta,coupling,v,w):
    D=X*X+Y*Y-v*v; tau=T-w
    return alpha*D**2/4+beta*tau**2/2+coupling*tau*D


def christoffel(coords, metric):
    inv=metric.inv(); n=len(coords)
    return [[[s.simplify(sum(inv[k,l]*(s.diff(metric[l,j],coords[i])+s.diff(metric[l,i],coords[j])-s.diff(metric[i,j],coords[l]))/2 for l in range(n)))
              for j in range(n)] for i in range(n)] for k in range(n)]


def mixed_divergence(M, coords, metric):
    """Covariant divergence nabla_mu M^mu_nu."""
    G=christoffel(coords,metric); n=len(coords)
    return s.Matrix([s.simplify(sum(s.diff(M[i,j],coords[i])+sum(G[i][i][k]*M[k,j]-G[k][i][j]*M[i,k] for k in range(n)) for i in range(n))) for j in range(n)])


def flrw_homogeneous(H, end=5., initial=None):
    """Prescribed a(t)=exp(H*t), fixed background, not Einstein evolution.
    Parameters alpha=1.5,beta=1,lambda=.5,v=1,w=0, dimensionless units.
    Seventh state integrates the exact energy balance work term.
    """
    initial=np.array([1.1,.1,.08,.02,.2,-.03,0.] if initial is None else initial,dtype=float)
    def rhs(t,y):
        X,Y,T=y[:3]; p=y[3:6]; D=X*X+Y*Y-1
        grad=np.array([X*(1.5*D+T),Y*(1.5*D+T),T+.5*D])
        return np.r_[p,-3*H*p-grad,-3*H*np.dot(p,p)]
    sol=solve_ivp(rhs,(0,end),initial,t_eval=np.linspace(0,end,201),rtol=1e-11,atol=1e-13,method='DOP853')
    if not sol.success: raise RuntimeError(sol.message)
    X,Y,T=sol.y[:3]; p=sol.y[3:6]; D=X*X+Y*Y-1
    U=.375*D*D+.5*T*T+.5*T*D
    rho=np.sum(p*p,axis=0)/2+U
    Q=np.exp(3*H*sol.t)*(X*p[1]-Y*p[0])
    return sol.t,rho,Q,sol.y[6],sol.y
