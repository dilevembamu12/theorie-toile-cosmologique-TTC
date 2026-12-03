"""TTC-R14: Einstein-scalar baseline, symbolic geometry and homogeneous tests.
All numerical parameters use a fixed common energy unit; no data calibration.
"""
from dataclasses import dataclass
import numpy as np
import sympy as s
from scipy.integrate import solve_ivp


@dataclass(frozen=True)
class Model:
    alpha: float = 1.5
    beta: float = 1.
    lam: float = .5
    v: float = 1.
    w: float = 0.
    Mpl: float = 1.
    Lambda: float = 0.

    def __post_init__(self):
        if not np.all(np.isfinite(list(vars(self).values()))):
            raise ValueError('finite parameters required')
        if self.beta <= 0 or self.alpha*self.beta <= 2*self.lam**2 or self.v <= 0 or self.Mpl <= 0:
            raise ValueError('stable scalar sector and positive Planck mass required')

    def potential(self,u):
        X,Y,T=np.asarray(u); D=X*X+Y*Y-self.v**2; tau=T-self.w
        A=self.alpha-2*self.lam**2/self.beta
        return self.beta*(tau+self.lam*D/self.beta)**2/2+A*D*D/4

    def gradient(self,u):
        X,Y,T=np.asarray(u); D=X*X+Y*Y-self.v**2; tau=T-self.w
        return np.array([X*(self.alpha*D+2*self.lam*tau),Y*(self.alpha*D+2*self.lam*tau),self.beta*tau+self.lam*D])

    def hessian_vacuum(self):
        return np.array([[2*self.alpha*self.v**2,0,2*self.lam*self.v],[0,0,0],[2*self.lam*self.v,0,self.beta]])


def einstein_tensor(coords,g):
    """R^rho_{sigma mu nu}=partial_mu Gamma^rho_{nu sigma}-... ."""
    n=len(coords); inv=g.inv()
    C=[[[s.simplify(sum(inv[a,d]*(s.diff(g[d,c],coords[b])+s.diff(g[d,b],coords[c])-s.diff(g[b,c],coords[d])) for d in range(n))/2) for c in range(n)] for b in range(n)] for a in range(n)]
    Ric=s.Matrix(n,n,lambda b,d:s.simplify(sum(s.diff(C[a][d][b],coords[a])-s.diff(C[a][a][b],coords[d])+sum(C[a][a][e]*C[e][d][b]-C[a][d][e]*C[e][a][b] for e in range(n)) for a in range(n))))
    R=s.simplify(s.trace(inv*Ric))
    return Ric,R,s.simplify(Ric-g*R/2)


def flrw(model,u0,p0,*,a0=1.,branch=1,end=10.,rtol=1e-10,atol=1e-12):
    """Flat FLRW with only canonical TTC and Lambda; evolve H, not imposed H(t)."""
    u,p=np.asarray(u0,float),np.asarray(p0,float)
    if u.shape!=(3,) or p.shape!=(3,) or not np.all(np.isfinite(np.r_[u,p,a0,end,rtol,atol])) or a0<=0 or end<=0 or branch not in (-1,1) or rtol<=0 or atol<=0:
        raise ValueError('invalid initial data')
    M2=model.Mpl**2; rho0=p@p/2+model.potential(u)
    rad=(rho0+M2*model.Lambda)/(3*M2)
    if rad<0: raise ValueError('initial Friedmann constraint has no real H')
    H0=branch*np.sqrt(rad)
    # log(a) avoids loss of positivity in the scale factor.
    z0=np.r_[u,p,np.log(a0),H0]
    def rhs(t,z):
        p=z[3:6]; H=z[7]
        return np.r_[p,-3*H*p-model.gradient(z[:3]),H,-p@p/(2*M2)]
    sol=solve_ivp(rhs,(0,end),z0,t_eval=np.linspace(0,end,401),method='DOP853',rtol=rtol,atol=atol)
    if not sol.success or not np.all(np.isfinite(sol.y)): raise RuntimeError(sol.message)
    u,p=sol.y[:3],sol.y[3:6]; a=np.exp(sol.y[6]); H=sol.y[7]
    K=np.sum(p*p,axis=0)/2; U=model.potential(u); rho=K+U; P=K-U
    C=3*M2*H*H-M2*model.Lambda-rho
    Q=a**3*(u[0]*p[1]-u[1]*p[0])
    acc=H*H-K/M2
    return dict(t=sol.t,u=u,p=p,a=a,H=H,rho=rho,P=P,C=C,Q=Q,acc=acc)


def frame_metric(F,dF,Mpl):
    """Einstein-frame scalar kinetic metric for Jordan F(u)R/2, K_J=I."""
    dF=np.asarray(dF,float)
    if dF.shape!=(3,) or not np.all(np.isfinite(np.r_[F,dF,Mpl])) or F<=0 or Mpl<=0:
        raise ValueError('positive finite F and Planck mass required')
    return Mpl**2/F*np.eye(3)+1.5*Mpl**2/F**2*np.outer(dF,dF)


def effective_masses(H,K):
    """Generalized Hessian eigenvalues in canonical Einstein-frame variables."""
    L=np.linalg.cholesky(K)
    V=np.linalg.solve(L,H)
    A=np.linalg.solve(L,V.T).T
    return np.linalg.eigvalsh(A)


def frame_matter_coupling(b,F,dF):
    if F<=0: raise ValueError('positive F required')
    return np.asarray(b,float)-np.asarray(dF,float)/(2*F)
