"""R19: G0 uncoupled, dilute single-mode, subhorizon averaged growth.
Units H0=c=hbar=1 for growth. No Boltzmann transfer or observational fit.
"""
import numpy as np
from scipy.integrate import solve_ivp

H_BAR=1.054571817e-34
EV_J=1.602176634e-19
C=299792458.
G=6.67430e-11
MPC=3.085677581491367e22
MSUN=1.98847e30


def hessian(u,alpha=1.5,beta=1.,lam=.5,v=1.,w=0.):
    X,Y,T=np.asarray(u,float); D=X*X+Y*Y-v*v; A=alpha*D+2*lam*(T-w)
    return np.array([[A+2*alpha*X*X,2*alpha*X*Y,2*lam*X],
                     [2*alpha*X*Y,A+2*alpha*Y*Y,2*lam*Y],
                     [2*lam*X,2*lam*Y,beta]])


def density_pressure_perturbation(p,grad,du,dp,Psi):
    dK=np.dot(p,dp)-np.dot(p,p)*Psi; dU=np.dot(grad,du)
    return dK+dU,dK-dU


def jeans(a,m,Om=.3):
    a=np.asarray(a,float)
    if not np.all(np.isfinite(a)) or np.any(a<=0) or not np.isfinite(m+Om) or m<=0 or Om<=0: raise ValueError('positive scale, mass and matter required')
    return (6*Om*m*m*a)**.25


def physical_jeans(a,m_eV,H0=70.,Om=.3):
    if not np.isfinite(H0) or H0<=0: raise ValueError('positive H0 required')
    H=H0*1000/MPC
    return jeans(a,m_eV*EV_J/(H_BAR*H),Om)*H*MPC/C


def core_mass(m_eV,R_kpc,product=3.925):
    if not np.all(np.isfinite([m_eV,R_kpc,product])) or min(m_eV,R_kpc,product)<=0: raise ValueError('positive mass, radius and product required')
    return product*H_BAR**2/(G*(m_eV*EV_J/C**2)**2*(R_kpc*MPC/1000))/MSUN


def growth(k,m,fs=5/6,Om=.3,ai=.05,af=1.,points=301,pressure=True,rtol=1e-9,atol=1e-11):
    """Two fluids: pressureless baryons/cold and averaged free scalar.
    Common initial delta=ai, d delta/d ln a=ai, not primordial transfer.
    k=0 is a formal pressureless diagnostic, not a subhorizon mode.
    """
    if not np.all(np.isfinite([k,m,fs,Om,ai,af,rtol,atol])) or k<0 or m<=0 or not 0<=fs<=1 or not 0<Om<=1 or not 0<ai<af or points<2 or min(rtol,atol)<=0: raise ValueError('invalid parameters')
    a=np.geomspace(ai,af,points); E=np.sqrt(Om*a**-3+1-Om)
    limits=dict(H_over_m=float(np.max(E)/m),k_over_am=float(k/(ai*m)),aH_over_k=float(np.max(a*E)/k) if k else None)
    if pressure and (limits['H_over_m']>.01 or limits['k_over_am']>.1 or (k and limits['aH_over_k']>.1)): raise ValueError('outside averaged subhorizon domain')
    def rhs(N,y):
        a=np.exp(N); E2=Om*a**-3+1-Om; frac=Om*a**-3/E2; drag=2-1.5*frac
        db,vb,ds,vs=y; grav=1.5*frac*((1-fs)*db+fs*ds)
        P=k**4/(4*m*m*a**4*E2) if pressure else 0.
        return [vb,grav-drag*vb,vs,grav-drag*vs-P*ds]
    sol=solve_ivp(rhs,(np.log(ai),np.log(af)),[ai]*4,t_eval=np.log(a),method='DOP853',rtol=rtol,atol=atol)
    if not sol.success or not np.all(np.isfinite(sol.y)): raise RuntimeError(sol.message)
    db,vb,ds,vs=sol.y; dm=(1-fs)*db+fs*ds; vm=(1-fs)*vb+fs*vs
    return dict(a=a,db=db,ds=ds,dm=dm,vm=vm,limits=limits)


def relative_power(k,m,fs=5/6,**kwargs):
    r=growth(k,m,fs,**kwargs); ref=growth(k,m,fs,pressure=False,**kwargs)
    return (r['dm']/ref['dm'])**2
