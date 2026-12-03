"""TTC-R17: spherical no-go diagnostics and leading single-mode SP approximation.
Dimensionless SP convention: lap V = psi**2, rho=psi**2/(4*pi), G=m=1.
No full relativistic oscillaton or observational calibration is claimed.
"""
import numpy as np
from scipy.integrate import solve_bvp, simpson, quad
from scipy.special import erf


def potential(g,T,alpha=1.5,beta=1.,lam=.5,v=1.,w=0.):
    D=g*g-v*v; tau=T-w
    return beta/2*(tau+lam*D/beta)**2+(alpha-2*lam*lam/beta)*D*D/4


def spherical_stress(g,dg,dT,T,omega,nu,f,**params):
    """Orthonormal density and pressures for harmonic phase, G0."""
    if f<=0: raise ValueError('static horizonless chart required')
    K=.5*omega**2*np.exp(-2*nu)*g*g
    D=.5*f*(dg*dg+dT*dT)
    U=potential(g,T,**params)
    return K+D+U,K+D-U,K-D-U


def spherical_rhs(r,y,omega,G=1.,alpha=1.5,beta=1.,lam=.5,v=1.,w=0.):
    """y = (mass, nu, Gamma, Gamma_prime, T, T_prime), r>0."""
    if r<=0 or G<=0 or beta<=0 or alpha*beta<=2*lam*lam or v<=0:
        raise ValueError('positive radius, G and stable parameters required')
    M,nu,g,dg,T,dT=np.asarray(y,float)
    f=1-2*G*M/r
    rho,pr,pt=spherical_stress(g,dg,dT,T,omega,nu,f,alpha=alpha,beta=beta,lam=lam,v=v,w=w)
    Mp=4*np.pi*r*r*rho
    nup=G*(M+4*np.pi*r**3*pr)/(r*r*f)
    fp=2*G*(M/r**2-Mp/r)
    D=g*g-v*v; tau=T-w
    friction=2*f/r+f*nup+fp/2
    return np.array([Mp,nup,dg,(g*(alpha*D+2*lam*tau)-omega**2*np.exp(-2*nu)*g-friction*dg)/f,dT,(beta*tau+lam*D-friction*dT)/f])


def solve_ground(R=30.,nodes=400,tol=1e-8):
    """Nodeless SP candidate, psi(0)=1; potential zero at infinity.
    psi(R)=0 and V'(R)+V(R)/R=0 approximate the decaying exterior.
    The returned solution is checked for a nodeless bound state, not certified unique.
    """
    if not np.isfinite(R) or R<10 or nodes<50 or tol<=0: raise ValueError('invalid mesh')
    x=np.linspace(0,R,nodes)
    # Gaussian with analytic Poisson potential in the adopted normalization.
    width=2.; p=np.exp(-x*x/(2*width**2)); mass=np.sqrt(np.pi)*width**3/4
    V=np.empty_like(x); V[0]=-width**2/2; V[1:]=-mass*erf(x[1:]/width)/x[1:]
    dV=np.zeros_like(x); dV[1:]=(mass*erf(x[1:]/width)-.5*width**2*x[1:]*np.exp(-(x[1:]/width)**2))/x[1:]**2
    y=np.array([p,-x*p/width**2,V,dV])
    S=np.diag([0.,-2.,0.,-2.])
    def fun(r,y,p):
        return np.vstack((y[1],2*(y[2]-p[0])*y[0],y[3],y[0]**2))
    def bc(a,b,p):
        return np.array([a[0]-1,a[1],a[3],b[0],b[3]+b[2]/R])
    sol=solve_bvp(fun,bc,x,y,p=[-.6],S=S,tol=tol,max_nodes=30000)
    if not sol.success: raise RuntimeError(sol.message)
    if sol.p[0]>=0 or np.min(sol.sol(np.linspace(0,R,2000))[0]) < -1e-8:
        raise RuntimeError('not a nodeless bound solution')
    return sol


def profile(sol,r,scale=1.):
    """Scaled SP solution; exterior Kepler continuation at truncated edge."""
    r=np.asarray(r,float)
    if scale<=0 or not np.isfinite(scale) or not np.all(np.isfinite(r)) or np.any(r<0): raise ValueError('invalid radius or scale')
    x=scale*r; R=sol.x[-1]; z=sol.sol(np.minimum(x,R))
    edge=R*R*sol.sol(R)[3]
    psi=np.where(x<=R,scale**2*z[0],0.)
    V=np.where(x<=R,scale**2*z[2],-scale**2*edge/np.maximum(x,1e-300))
    mass=scale*np.where(x<=R,x*x*z[3],edge)
    v2=np.divide(mass,r,out=np.zeros_like(r),where=r>0)
    return psi,V,mass,v2


def diagnostics(sol,points=6001):
    r=np.linspace(0,sol.x[-1],points); p,dp,V,dV=sol.sol(r)
    N=simpson(r*r*p*p,x=r)
    K=simpson(r*r*dp*dp/2,x=r)
    W=simpson(r*r*V*p*p/2,x=r)
    M=r[-1]**2*dV[-1]
    _,_,mass,v2=profile(sol,r)
    i=int(np.argmax(v2)); rh=np.interp(M/2,mass,r)
    return dict(mu=float(sol.p[0]),mass=float(M),density_mass=float(N),kinetic=float(K),binding=float(W),energy=float(K+W),virial=float(2*K+W),eigen_balance=float(sol.p[0]*N-K-2*W),half_mass_radius=float(rh),peak_radius=float(r[i]),peak_velocity=float(np.sqrt(v2[i])),max_collocation_residual=float(np.max(sol.rms_residuals)),nodes=int(len(sol.x)))


def projected_mass(sol,b,scale=1.):
    """Mass within a cylinder, using exact spherical shell fractions.
    Density is zero beyond the numerical truncation; leading weak lensing only.
    """
    if b<=0 or scale<=0 or not np.isfinite(b+scale): raise ValueError('positive finite b and scale required')
    x=scale*b; R=sol.x[-1]
    if x>=R: return float(scale*R*R*sol.sol(R)[3])
    inner=quad(lambda r:r*r*sol.sol(r)[0]**2,0,x,epsabs=1e-10)[0]
    # Stable evaluation of 1-sqrt(1-(x/r)^2).
    def outer(r):
        q=(x/r)**2
        return r*r*sol.sol(r)[0]**2*q/(1+np.sqrt(max(0.,1-q)))
    return float(scale*(inner+quad(outer,x,R,epsabs=1e-10)[0]))


def dilation_energy(K,W,a):
    """Fixed-mass dilation psi_a(r)=a^(3/2) psi(a*r)."""
    return a*a*K+a*W
