"""Stationary spherical GPP diagnostic, G=m=1, rho=psi^2/(4 pi).
eta=g/(4 pi) in these units. Central psi fixed to 1; no claim of dynamical stability.
"""
import numpy as np
from scipy.integrate import solve_bvp, simpson
from scipy.special import erf
from ttc_interactions import match


def solve(eta=0., Mb=0., b=2., R=30., nodes=400, tol=1e-7):
    if not np.all(np.isfinite([eta,Mb,b,R,tol])) or Mb<0 or b<=0 or R<10 or nodes<50 or tol<=0: raise ValueError('invalid input')
    x=np.linspace(0,R,nodes); p=np.exp(-x*x/8); M=np.sqrt(np.pi)*2
    V=np.empty_like(x); V[0]=-2; V[1:]=-M*erf(x[1:]/2)/x[1:]
    dV=np.zeros_like(x); dV[1:]=(M*erf(x[1:]/2)-2*x[1:]*np.exp(-x[1:]**2/4))/x[1:]**2
    def fun(r,y,e):
        return np.vstack((y[1],2*(y[2]-Mb/np.sqrt(r*r+b*b)+eta*y[0]**2-e[0])*y[0],y[3],y[0]**2))
    def bc(a,z,e):return np.array([a[0]-1,a[1],a[3],z[0],z[3]+z[2]/R])
    sol=solve_bvp(fun,bc,x,np.array([p,-x*p/4,V,dV]),p=[-.7],S=np.diag([0.,-2.,0.,-2.]),tol=tol,max_nodes=30000)
    if not sol.success or sol.p[0]>=0 or min(sol.sol(np.linspace(0,R,3000))[0])<-1e-7:raise RuntimeError('no accepted nodeless bound solution: '+sol.message)
    return sol


def diagnostics(sol,eta=0.,Mb=0.,b=2.,points=8001):
    r=np.linspace(0,sol.x[-1],points);p,dp,V,dV=sol.sol(r); d=r*r*p*p; M=r*r*dV
    K=simpson(r*r*dp*dp/2,x=r);W=simpson(d*V/2,x=r);I=eta/2*simpson(r*r*p**4,x=r)
    B=simpson(-Mb*d/np.sqrt(r*r+b*b),x=r); Q=simpson(Mb*d*r*r/(r*r+b*b)**1.5,x=r)
    # external Plummer term: second derivative of E_b(s) at fixed mass
    B2=simpson(3*Mb*d*b*b*r*r/(r*r+b*b)**2.5,x=r)
    v2=np.divide(M+Mb*r**3/(r*r+b*b)**1.5,r,out=np.zeros_like(r),where=r>0)
    return dict(eta=eta,Mb=Mb,b=b,mass=float(M[-1]),radius=float(np.interp(M[-1]/2,M,r)),mu=float(sol.p[0]),K=K,W=W,I=I,B=B,virial=2*K+W+3*I-Q,eigen=float(sol.p[0]*M[-1]-K-2*W-2*I-B),dilation_curvature=2*K+6*I+B2,vmax=float(np.sqrt(max(v2))),residual=float(max(sol.rms_residuals)))


def jeans(m,eta_density,rho,G=1.):
    """Physical k_J in natural units; eta_density is g*rho/m^2 = c_s^2."""
    if m<=0 or rho<=0 or G<=0:raise ValueError('positive m,rho,G')
    A=1/(4*m*m);B=eta_density;D=4*np.pi*G*rho;root=np.sqrt(B*B+4*A*D)
    k2=2*D/(root+B) if B>=0 else (root-B)/(2*A)
    return np.sqrt(k2)


def lifetime(m_eV,ratio):
    """Vacuum perturbative lifetime in seconds for Gamma/m fixed."""
    if m_eV<=0 or ratio<0:raise ValueError('invalid mass/width')
    return np.inf if ratio==0 else 6.582119569e-16/(m_eV*ratio)


def gaussian_equilibria(M,eta):
    """Gaussian psi at fixed mass, width R. E=A/R^2-B/R+C/R^3."""
    if M<=0:raise ValueError('positive mass')
    A=3*M/4;B=M*M/np.sqrt(2*np.pi);C=eta*M*M*np.sqrt(2/np.pi)/2
    # normalization integral of psi^2 r^2 = M; I=eta/2 integral psi^4 r^2
    disc=A*A+3*B*C
    if disc<0:return []
    return [(float(r),float(2*A/r**4+6*C/r**5)) for r in [(A+np.sqrt(disc))/B,(A-np.sqrt(disc))/B] if r>0]
