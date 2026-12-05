"""R23.A06.C: paired translation curvature diagnostics, not BdG frequencies."""
import argparse,json,pathlib,sys,time
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_stability import stationary
from ttc_constrained import refine
from ttc_translation import analyze
from run_localized_spectrum import CASES

def run(case,n,L=20.):
    eta,M=CASES[case]
    b=Box(n,L,eta)
    raw=stationary(b,M)
    if np.linalg.norm(raw.imag)>1e-10*np.linalg.norm(raw): raise ValueError('complex profile')
    q,mu,ref=refine(b,raw.real)
    result=dict(case=case,eta=eta,M=M,n=n,L=L,mu=mu,refinement=ref,
                mass_error=abs(b.mass(q)/M-1),spectral_stability_validated=False)
    for exclude in (False,True):
        key='excluded' if exclude else 'included'
        start=time.perf_counter()
        try:
            result[key]=analyze(b,q,mu,exclude=exclude)
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:
            result[key]=dict(error=type(e).__name__+': '+str(e),all_modes_accepted=False)
        result[key]['seconds']=time.perf_counter()-start
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--case',type=int,choices=range(3),required=True)
    p.add_argument('--n',type=int,choices=[8,16,24,32,36,48,60,72],required=True)
    p.add_argument('--L',type=float,default=20.)
    a=p.parse_args()
    print(json.dumps(run(a.case,a.n,a.L),indent=2,allow_nan=False))
