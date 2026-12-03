"""Linear conformally coupled canonical TTC, natural units."""
import numpy as np

def spectrum(alpha=1.5,beta=1.,lam=.5,v=1.):
    H=np.array([[2*alpha*v*v,2*lam*v],[2*lam*v,beta]])
    m2,V=np.linalg.eigh(H)
    if np.any(m2<=0): raise ValueError('positive massive sector required')
    return np.sqrt(m2),V

def coupling(cg,ct,v=1.,M=1.):
    if M<=0: raise ValueError('positive scale required')
    return np.array([cg*v/M**2,ct/M])

def force_ratio(r,m,V,b,G=1.):
    """Point source, linear weak field, ratio of scalar to Newton attraction."""
    r=np.asarray(r,float); m=np.asarray(m,float); b=np.asarray(b,float)
    if np.any(r<0) or G<=0 or np.any(m<0): raise ValueError('invalid inputs')
    x=r[...,None]*m
    return np.sum((V.T@b)**2*(1+x)*np.exp(-x),axis=-1)/(4*np.pi*G)

def perturbation(r,m,V,b,mass=1):
    r=np.asarray(r,float)
    if np.any(r<=0): raise ValueError('exterior only')
    return (-mass/(4*np.pi)*np.exp(-r[...,None]*m)/r[...,None]*(V.T@b))@V.T

def conformal_potentials(Psi,Phi,lnA):
    return Psi+lnA,Phi-lnA

def dust_exchange(rho,b,udot,H):
    return -3*H*rho+rho*np.dot(b,udot)
