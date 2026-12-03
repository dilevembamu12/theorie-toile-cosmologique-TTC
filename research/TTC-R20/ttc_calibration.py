"""R20 pilot, conditional diagnostics, no full observational likelihood."""
from pathlib import Path
import sys, csv, hashlib
import numpy as np
from scipy.optimize import minimize_scalar, least_squares
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'TTC-R17'))
sys.path.insert(0,str(BASE.parent/'TTC-R19'))
from ttc_selfgrav import solve_ground, diagnostics, profile
from ttc_growth import physical_jeans, H_BAR, EV_J, C, G, MPC, MSUN

MASS_GRID=np.linspace(-24,-20,81)
FDM_LIMIT=2e-21
REJECT_SCORE=4.
FILES={'sparc-pilot.csv':'de10edc65d7584e27cc4f9096e089db80bc761c3021931706c530e6e6c4d6648','cc-pilot.csv':'cadb31403c0f78119476d552b068786ba77b96894a3295147257da6a27069e09','PROTOCOL.md':'e1f1becd8889f13f48fed0937d3f44a62f91aee485afc8dd1bc8b217b499aeeb'}

def verify_inputs():
    for name,digest in FILES.items():
        if hashlib.sha256((BASE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('input hash mismatch: '+name)

def load_data():
    verify_inputs()
    groups={}
    with (BASE/'sparc-pilot.csv').open() as f:
        for row in csv.DictReader(f):
            groups.setdefault(row['galaxy'],[]).append([float(row[k]) for k in ('R_kpc','Vobs','eV','Vgas','Vdisk','Vbul')])
    groups={k:np.array(v) for k,v in groups.items()}
    with (BASE/'cc-pilot.csv').open() as f:
        cc=np.array([[float(r[k]) for k in ('z','H','sigma')] for r in csv.DictReader(f)])
    for d in groups.values():
        if not np.all(np.isfinite(d)) or np.any(d[:,:3]<=0) or np.any(np.diff(d[:,0])<=0):raise ValueError('invalid SPARC rows')
    if not np.all(np.isfinite(cc)) or np.any(cc<=0):raise ValueError('invalid CC rows')
    return groups,cc

def split(d):
    n=2*len(d)//3
    if n<3 or len(d)-n<1:raise ValueError('insufficient radii')
    return d[:n],d[n:]

def baryon2(d):
    return d[:,3]*abs(d[:,3])+.5*d[:,4]*abs(d[:,4])+.7*d[:,5]*abs(d[:,5])

def vtotal(d,halo2):
    v2=baryon2(d)+halo2
    if np.any(v2<0):raise ValueError('negative total circular speed squared')
    return np.sqrt(v2)

def core2(sol,r,m_eV,Rhalf):
    if not np.all(np.isfinite([m_eV,Rhalf])) or min(m_eV,Rhalf)<=0:raise ValueError('positive mass and radius required')
    # R17 dimensionless scale s = x_half * reduced Compton length / Rhalf.
    xhalf=diagnostics_cached(sol)['half_mass_radius']
    length=H_BAR*C/(m_eV*EV_J)
    s=xhalf*length/(Rhalf*MPC/1000)
    _,_,_,v2=profile(sol,np.asarray(r)*MPC/1000/length,scale=s)
    return v2*(C/1000)**2

def diagnostics_cached(sol):
    if not hasattr(sol,'_r20_diagnostics'):sol._r20_diagnostics=diagnostics(sol)
    return sol._r20_diagnostics

def nfw2(r,rs,vs):
    if min(rs,vs)<=0:raise ValueError('positive scale required')
    x=np.asarray(r)/rs
    return vs**2*(np.log1p(x)-x/(1+x))/(x*(np.log(2)-.5))

def residual(d,pred,floor=5.):
    return (pred-d[:,1])/np.hypot(d[:,2],floor)

def chi2(d,pred,floor=5.):
    return float(np.sum(residual(d,pred,floor)**2))

def fit_core(sol,train,m,floor=5.):
    def objective(logR):return chi2(train,vtotal(train,core2(sol,train[:,0],m,np.exp(logR))),floor)
    grid=np.linspace(np.log(.05),np.log(100),60); vals=[objective(x) for x in grid]
    candidates=[(vals[0],grid[0]),(vals[-1],grid[-1])]
    for i in range(1,len(grid)-1):
        if vals[i]<=vals[i-1] and vals[i]<=vals[i+1]:
            opt=minimize_scalar(objective,bounds=(grid[i-1],grid[i+1]),method='bounded',options={'xatol':1e-9})
            candidates.append((opt.fun,opt.x))
    score,logR=min(candidates)
    return float(np.exp(logR)),float(score)

def fit_nfw(train,floor=5.):
    def fun(x):return residual(train,vtotal(train,nfw2(train[:,0],*np.exp(x))),floor)
    bounds=(np.log([.05,1.]),np.log([200.,1000.]))
    fits=[least_squares(fun,np.log([r,v]),bounds=bounds,xtol=1e-11,ftol=1e-11,gtol=1e-11) for r in (1.,10.,50.) for v in (30.,100.,250.)]
    best=min(fits,key=lambda s:np.sum(s.fun**2)); return np.exp(best.x)

def fit_common(sol,groups,floor=5.,grid=MASS_GRID,min_mass=0.):
    train={n:split(d)[0] for n,d in groups.items()}
    rows=[]
    for logm in grid:
        m=10.**logm
        if m<min_mass:continue
        fits={n:fit_core(sol,d,m,floor) for n,d in train.items()}
        rows.append((sum(v[1] for v in fits.values()),m,fits))
    if not rows:raise ValueError('empty mass grid')
    score,m,fits=min(rows,key=lambda x:x[0])
    return m,fits,[(float(x[1]),float(x[0])) for x in rows]

def evaluate(sol,groups,m,fits,floor=5.,with_rows=False):
    out={}
    for name,d in groups.items():
        tr,te=split(d); R,_=fits[name]; rs,vs=fit_nfw(tr,floor)
        models={'baryons':vtotal(d,0.),'core':vtotal(d,core2(sol,d[:,0],m,R)),'nfw':vtotal(d,nfw2(d[:,0],rs,vs))}
        row={'Rhalf_kpc':R,'nfw_rs_kpc':float(rs),'nfw_vs_kms':float(vs),'n_train':len(tr),'n_test':len(te)}
        for n,p in models.items():row[n]={'train_chi2':chi2(tr,p[:len(tr)],floor),'test_chi2':chi2(te,p[len(tr):],floor),'test_rmse_kms':float(np.sqrt(np.mean((p[len(tr):]-te[:,1])**2)))}
        if with_rows:row['points']=[dict(r=float(a[0]),obs=float(a[1]),err=float(a[2]),test=i>=len(tr),**{n:float(p[i]) for n,p in models.items()}) for i,a in enumerate(d)]
        out[name]=row
    aggregate={n:sum(v[n]['test_chi2'] for v in out.values())/sum(v['n_test'] for v in out.values()) for n in ('baryons','core','nfw')}
    return dict(m_eV=m,galaxies=out,heldout_score=aggregate,core_rejected=aggregate['core']>REJECT_SCORE)

def H_model(z,H0,Om):
    return H0*np.sqrt(Om*(1+z)**3+9e-5*(1+z)**4+1-Om-9e-5)

def fit_cc(cc):
    tr=cc[cc[:,0]<1]; te=cc[cc[:,0]>=1]
    def resid(x,d):return (H_model(d[:,0],*x)-d[:,1])/d[:,2]
    opt=least_squares(lambda x:resid(x,tr),[70,.3],bounds=([50,.05],[90,.6]),xtol=1e-12,ftol=1e-12,gtol=1e-12)
    H0,Om=opt.x
    return dict(H0=float(H0),Om=float(Om),n_train=len(tr),n_test=len(te),train_chi2=float(np.sum(resid(opt.x,tr)**2)),test_chi2=float(np.sum(resid(opt.x,te)**2)),mass_identifiable=False,covariance_complete=False)

def run():
    groups,cc=load_data(); sol=solve_ground(); cosmo=fit_cc(cc); result={}
    for floor in (5.,0.):
        m,fits,grid=fit_common(sol,groups,floor); limited=fit_common(sol,groups,floor,min_mass=FDM_LIMIT)
        free=evaluate(sol,groups,m,fits,floor,with_rows=floor==5.); restricted=evaluate(sol,groups,limited[0],limited[1],floor)
        free['jeans_Mpc_inv']=float(physical_jeans(1,m,cosmo['H0'],cosmo['Om']));free['H0_over_mass']=float(H_BAR*(cosmo['H0']*1000/MPC)/(m*EV_J))
        free['conditional_FDM_limit_met']=bool(m>=FDM_LIMIT)
        result[str(floor)]={'free':free,'restricted':restricted,'mass_grid':grid}
    return dict(rotation=result,cc=cosmo,cassini=dict(predicted_gamma_minus_one=0.,observed=2.1e-5,sigma=2.3e-5,z_score=float(-2.1/2.3)),conditional_FDM_limit_eV=FDM_LIMIT,input_sha256=FILES,galactic_lensing_validated=False,full_joint_likelihood=False)
