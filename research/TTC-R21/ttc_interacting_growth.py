"""R21.F late subhorizon dilute two-fluid contact benchmark, not a primordial transfer."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'TTC-R19'))
from ttc_growth import G,C,MPC,H_BAR,EV_J,growth

def parameters(m_eV,R_kpc,H0=70.,Om=.3,fs=5/6):
    if not np.all(np.isfinite([m_eV,R_kpc,H0,Om,fs])) or min(m_eV,H0,Om)<=0 or Om>1 or not 0<=fs<=1:raise ValueError('invalid parameters')
    H=H0*1000/MPC; R=abs(R_kpc)*MPC/1000
    # Signed radius encodes sign of contact, not a physical negative radius.
    return m_eV*EV_J/(H_BAR*H),np.sign(R_kpc)*1.5*Om*fs*(H*R/C)**2/np.pi**2,H*MPC/C

def evolve(k_mpc,m_eV,R_kpc,*,H0=70.,Om=.3,fs=5/6,ai=.05,af=1.,points=301,quantum=True,contact=True,rtol=1e-9,atol=1e-11):
    m,S,unit=parameters(m_eV,R_kpc,H0,Om,fs); k=k_mpc/unit
    if not np.all(np.isfinite([k,ai,af,rtol,atol])) or k<0 or not 0<ai<af or points<2 or min(rtol,atol)<=0:raise ValueError('invalid integration')
    if not contact:S=0.
    a=np.geomspace(ai,af,points); E=np.sqrt(Om*a**-3+1-Om)
    limits=dict(H_over_m=float(max(E)/m),k_over_am=float(k/(ai*m)),aH_over_k=float(max(a*E)/k) if k else None,abs_cs2_over_c2=float(abs(S)/ai**3))
    if limits['H_over_m']>.01 or limits['k_over_am']>.1 or (k and limits['aH_over_k']>.1) or limits['abs_cs2_over_c2']>.01:raise ValueError('outside dilute subhorizon domain')
    def rhs(N,y):
        a=np.exp(N); E2=Om*a**-3+1-Om; frac=Om*a**-3/E2
        db,vb,ds,vs=y; grav=1.5*frac*((1-fs)*db+fs*ds); drag=2-1.5*frac
        P=((k**4/(4*m*m*a**4) if quantum else 0.)+S*k*k/a**5)/E2
        return vb,grav-drag*vb,vs,grav-drag*vs-P*ds
    sol=solve_ivp(rhs,(np.log(ai),np.log(af)),[ai]*4,t_eval=np.log(a),method='DOP853',rtol=rtol,atol=atol)
    if not sol.success or not np.all(np.isfinite(sol.y)):raise RuntimeError(sol.message)
    db,vb,ds,vs=sol.y
    return dict(a=a,dm=(1-fs)*db+fs*ds,ds=ds,db=db,limits=limits)

def jeans(a,m_eV,R_kpc,H0=70.,Om=.3,fs=5/6):
    # Reference balance against total density, not exact mixture eigenvalue.
    m,S,unit=parameters(m_eV,R_kpc,H0,Om,fs)
    if not np.isfinite(a) or a<=0:raise ValueError('invalid scale')
    A=1/(4*m*m*a**4); B=S/a**5; D=1.5*Om/a**3
    root=np.hypot(B,2*np.sqrt(A*D))
    x=2*D/(root+B) if B>=0 else (root-B)/(2*A)
    return float(np.sqrt(x)*unit)

def run():
    R=json.loads((Path(__file__).parent/'tf-benchmark.json').read_text())['5.0']['R_kpc']; m=2e-21
    rows=[]
    for k in (.1,1.,5.,10.,20.,30.,50.,100.):
        ref=evolve(k,m,R,quantum=False,contact=False)['dm'][-1]
        free=evolve(k,m,R,contact=False)['dm'][-1]
        rep=evolve(k,m,R)['dm'][-1]
        rows.append(dict(k=k,free=float((free/ref)**2),repulsive=float((rep/ref)**2)))
    return dict(R_kpc=R,m_eV=m,ai=.05,fs=5/6,rows=rows,jeans=[dict(a=a,free=jeans(a,m,0),repulsive=jeans(a,m,R)) for a in (.05,.1,.5,1.)],limits=evolve(100,m,R)['limits'],observational_validation=False)
if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
