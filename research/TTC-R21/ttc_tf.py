"""R21.E pilot: isolated n=1 TF profile plus fixed SPARC baryon velocities.
Not a self-consistent baryonic GPP solution. Same holdout as R20.
"""
from pathlib import Path
import csv, hashlib
import numpy as np
from scipy.optimize import minimize_scalar
BASE=Path(__file__).resolve().parent.parent/'TTC-R20'
G=4.30091727003628e-6 # kpc (km/s)^2 / Msun
GN=6.70883e-57 # eV^-2
KPC=3.085677581491367e19
HBARC=1.973269804e-7 # eV m
HBAR=6.582119569e-16 # eV s
C=299792.458 # km/s
YEAR=31557600.

def load():
    p=BASE/'sparc-pilot.csv'
    if hashlib.sha256(p.read_bytes()).hexdigest()!='de10edc65d7584e27cc4f9096e089db80bc761c3021931706c530e6e6c4d6648':raise ValueError('input changed')
    groups={}
    with p.open() as f:
        for row in csv.DictReader(f):groups.setdefault(row['galaxy'],[]).append([float(row[k]) for k in ('R_kpc','Vobs','eV','Vgas','Vdisk','Vbul')])
    return {k:np.array(v) for k,v in groups.items()}

def fraction(r,R):
    if R<=0 or np.any(np.asarray(r)<0):raise ValueError('invalid radius')
    x=np.minimum(np.pi*np.asarray(r)/R,np.pi)
    return np.where(x<1e-3,x**3*(1/3-x*x/30+x**4/840)/np.pi,(np.sin(x)-x*np.cos(x))/np.pi)

def baryons(d):return d[:,3]*abs(d[:,3])+.5*d[:,4]*abs(d[:,4])+.7*d[:,5]*abs(d[:,5])
def predict(d,R,M):
    v2=baryons(d)+G*M*fraction(d[:,0],R)/d[:,0]
    if np.any(v2<0):raise ValueError('negative total speed squared')
    return np.sqrt(v2)
def score(d,p,floor):return float(np.sum(((p-d[:,1])/np.hypot(d[:,2],floor))**2))
def fit_mass(d,R,floor):
    # squared-velocity prediction monotone; objective in mass convex when baryon2+halo2>0.
    h=G*fraction(d[:,0],R)/d[:,0]; lower=max(1e4,float(np.max(-baryons(d)/h))*(1+1e-12));upper=1e13
    if lower>=upper:raise ValueError('mass bounds')
    fit=minimize_scalar(lambda x:score(d,predict(d,R,np.exp(x)),floor),bounds=(np.log(lower),np.log(upper)),method='bounded',options={'xatol':1e-11})
    return float(np.exp(fit.x)),float(fit.fun)
def fit(groups,floor=5.):
    tr={k:d[:2*len(d)//3] for k,d in groups.items()}
    def obj(logR):return sum(fit_mass(d,np.exp(logR),floor)[1] for d in tr.values())
    grid=np.linspace(np.log(.05),np.log(100),201); vals=[obj(x) for x in grid];opts=[(vals[0],grid[0]),(vals[-1],grid[-1])]
    for i in range(1,len(grid)-1):
        if vals[i]<=vals[i-1] and vals[i]<=vals[i+1]:
            o=minimize_scalar(obj,bounds=(grid[i-1],grid[i+1]),method='bounded',options={'xatol':1e-10});opts.append((o.fun,o.x))
    R=float(np.exp(min(opts)[1]));return R,{k:fit_mass(d,R,floor)[0] for k,d in tr.items()}
def coupling(m,R):return 4*GN*m*m*(R*KPC/HBARC)**2/np.pi

def run():
    groups=load();out={}
    for floor in (5.,0.):
        R,masses=fit(groups,floor); rows={};m=2e-21;g=coupling(m,R)
        for name,d in groups.items():
            n=2*len(d)//3;p=predict(d,R,masses[name]);v2=G*masses[name]/R
            rows[name]=dict(M_sun=masses[name],train_chi2=score(d[:n],p[:n],floor),test_chi2=score(d[n:],p[n:],floor),rmse=float(np.sqrt(np.mean((p[n:]-d[n:,1])**2))),n_test=len(d)-n,central_density_Msun_kpc3=np.pi*masses[name]/(4*R**3),quantum_to_contact_central=float((HBARC/(m*R*KPC))**2/(2*v2/C**2)))
        agg=sum(x['test_chi2'] for x in rows.values())/30
        out[str(floor)]=dict(R_kpc=R,g_eV_minus2=g,m_eV=m,galaxies=rows,heldout_score=agg,rejected=agg>4)
    return out
if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2,allow_nan=False))
