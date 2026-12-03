"""R18: G0 FLRW background, optional universal conformal dust coupling.
Natural units; a is dimensionless, k has units E^2. No observational fit.
"""
from dataclasses import dataclass
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp, quad
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'TTC-R14'))
from ttc_gravity import Model

@dataclass(frozen=True)
class Fluids:
    baryon: float = 0.
    cold: float = 0.
    radiation: float = 0.
    k: float = 0.
    cg: float = 0.
    ct: float = 0.
    M: float = 1.
    def __post_init__(self):
        if not np.all(np.isfinite(list(vars(self).values()))) or min(self.baryon,self.cold,self.radiation)<0 or self.M<=0:
            raise ValueError('invalid fluid or coupling parameters')
    def lnA(self,model,u):
        X,Y,T=np.asarray(u)
        return self.cg*(X*X+Y*Y-model.v**2)/(2*self.M**2)+self.ct*(T-model.w)/self.M
    def b(self,u):
        X,Y,T=np.asarray(u)
        return np.array([self.cg*X/self.M**2,self.cg*Y/self.M**2,self.ct/self.M+0*T])
    def densities(self,model,u,N):
        factor=np.exp(self.lnA(model,u)-3*N)
        return self.baryon*factor,self.cold*factor,self.radiation*np.exp(-4*N)

def quantities(model,fluids,u,p,N,H):
    rb,rc,rr=fluids.densities(model,u,N)
    K=np.sum(p*p,axis=0)/2; U=model.potential(u); rho=K+U
    curv=fluids.k*np.exp(-2*N); M2=model.Mpl**2
    dH=-(rb+rc+4*rr/3+2*K)/(2*M2)+curv
    C=3*M2*(H*H+curv)-M2*model.Lambda-rb-rc-rr-rho
    exchange=(rb+rc)*np.sum(fluids.b(u)*p,axis=0)
    return dict(rb=rb,rc=rc,rr=rr,K=K,U=U,rho=rho,P=K-U,dH=dH,C=C,exchange=exchange,acc=H*H+dH)

def evolve(model,fluids,u0,p0,*,a0=1.,duration=1.,branch=1,points=1001,rtol=1e-10,atol=1e-12):
    """Independent H and log(a) evolution, not constraint projection."""
    u,p=np.asarray(u0,float),np.asarray(p0,float)
    if u.shape!=(3,) or p.shape!=(3,) or not np.all(np.isfinite(np.r_[u,p,a0,duration,rtol,atol])) or a0<=0 or duration<=0 or branch not in (-1,1) or points<2 or min(rtol,atol)<=0:
        raise ValueError('invalid initial data')
    N=np.log(a0); q=quantities(model,fluids,u,p,N,0.)
    H2=-q['C']/(3*model.Mpl**2)
    if H2<0: raise ValueError('initial Friedmann constraint has no real root')
    H=branch*np.sqrt(H2)
    def rhs(t,y):
        u,p,N,H=y[:3],y[3:6],y[6],y[7]
        q=quantities(model,fluids,u,p,N,H)
        dp=-3*H*p-model.gradient(u)-(q['rb']+q['rc'])*fluids.b(u)
        return np.r_[p,dp,H,q['dH'],q['exchange']]
    sol=solve_ivp(rhs,(0,duration),np.r_[u,p,N,H,0.],method='DOP853',t_eval=np.linspace(0,duration,points),rtol=rtol,atol=atol)
    if not sol.success or not np.all(np.isfinite(sol.y)): raise RuntimeError(sol.message)
    u,p,N,H=sol.y[:3],sol.y[3:6],sol.y[6],sol.y[7]
    q=quantities(model,fluids,u,p,N,H)
    A=np.exp(fluids.lnA(model,u)); a=np.exp(N); dlnA=np.sum(fluids.b(u)*p,axis=0)
    return dict(t=sol.t,u=u,p=p,a=a,H=H,Q=a**3*(u[0]*p[1]-u[1]*p[0]),A=A,a_phys=A*a,H_phys=(H+dlnA)/A,exchange_integral=sol.y[8],**q)

def lcdm_E(z,Om=.3,Or=9e-5,Ok=0.):
    z=np.asarray(z,float); Ol=1-Om-Or-Ok
    if not np.all(np.isfinite(np.r_[z.ravel(),Om,Or,Ok])) or np.any(z<=-1) or min(Om,Or,Ol)<0: raise ValueError('invalid reference cosmology')
    E2=Om*(1+z)**3+Or*(1+z)**4+Ok*(1+z)**2+Ol
    if np.any(E2<=0): raise ValueError('non-expanding reference branch')
    return np.sqrt(E2)

def lcdm_distances(z,Om=.3,Or=9e-5,Ok=0.):
    """Distances in c/H0 units, time in H0^-1; uncoupled reference only."""
    if z<0 or not np.isfinite(z): raise ValueError('nonnegative redshift required')
    chi=quad(lambda x:1/lcdm_E(x,Om,Or,Ok),0,z,epsabs=1e-11)[0]
    dm=chi if Ok==0 else ((np.sinh if Ok>0 else np.sin)(np.sqrt(abs(Ok))*chi)/np.sqrt(abs(Ok)))
    lookback=quad(lambda x:1/((1+x)*lcdm_E(x,Om,Or,Ok)),0,z,epsabs=1e-11)[0]
    return dict(DC=chi,DM=dm,DL=(1+z)*dm,DA=dm/(1+z),lookback=lookback)

def oscillation_benchmark(m=80.,duration=2.,points=5001):
    """Exact homogeneous decoupled T oscillator; replaces the cold dust component.
    H(0)=1, Mpl=1; all densities normalized at a(0)=1.
    """
    if m<=0: raise ValueError('positive mass required')
    model=Model(beta=m*m,lam=0,Lambda=3*.69991)
    fluids=Fluids(baryon=.15,radiation=.00027)
    r=evolve(model,fluids,[1,0,np.sqrt(1.5)/m],[0,0,0],duration=duration,points=points)
    E=lcdm_E(1/r['a']-1)
    # Time-average pressure over complete oscillations after one initial period.
    p=r['p'][2]; turns=np.flatnonzero((p[:-1]>0)&(p[1:]<=0))+1
    wbar=[]
    for i,j in zip(turns[:-1],turns[1:]):
        wbar.append(float(np.trapezoid(r['P'][i:j+1],r['t'][i:j+1])/np.trapezoid(r['rho'][i:j+1],r['t'][i:j+1])))
    return r,dict(m=m,max_constraint=float(np.max(np.abs(r['C']))),max_H_relative_error=float(np.max(np.abs(r['H']/E-1))),final_a=float(r['a'][-1]),final_comoving_density=float((r['rho']*r['a']**3)[-1]),max_abs_cycle_w=float(np.max(np.abs(wbar))) if wbar else None,cycles=len(wbar))
