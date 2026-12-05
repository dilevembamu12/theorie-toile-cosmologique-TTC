"""R23.A07.B: localized GPP BdG diagnostics, no global stability certification."""
import argparse,json,pathlib,sys,time
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_stability import stationary
from ttc_constrained import refine,symmetric_dense
from ttc_bdg_generalized import solve
from run_localized_spectrum import CASES

def run(case,n=24,L=20.,count=6,maxiter=400,stationary_tol=1e-8):
    eta,M=CASES[case]
    box=Box(n,L,eta)
    raw=stationary(box,M)
    imag=float(np.linalg.norm(raw.imag)/np.linalg.norm(raw))
    if imag>1e-10: raise ValueError("background not real")
    phi,mu,ref=refine(box,raw.real,tol=stationary_tol,maxiter=6000)
    out=dict(case=case,eta=eta,M=M,n=n,L=L,mu=mu,refinement=ref,
             mass_error=abs(box.mass(phi)/M-1),imaginary_fraction=imag,
             profile=box.diagnostics(phi),spectral_stability_validated=False)
    start=time.perf_counter()
    try:
        out['bdg']=solve(box,phi,mu,count=count,maxiter=maxiter,stationary_tol=stationary_tol)
    except (ValueError,RuntimeError,np.linalg.LinAlgError) as exc:
        out['bdg']=dict(status='solver_failed',error=str(exc),modes=[],
                        spectral_stability_validated=False)
    out['seconds']=time.perf_counter()-start
    if n==8:
        try:
            dense=symmetric_dense(box,phi,mu)
            out['dense_omega_squared_lowest']=dense[:count].tolist()
            modes=out['bdg']['modes']
            if len(modes)==count:
                out['dense_max_abs_error']=float(np.max(np.abs(dense[:count]-[m['omega_squared'] for m in modes])))
        except (ValueError,np.linalg.LinAlgError) as exc:
            out['dense_gate']=str(exc)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--case',type=int,choices=range(3),required=True)
    p.add_argument('--n',type=int,choices=[8,16,24,32,48,64],required=True)
    p.add_argument('--L',type=float,default=20.)
    p.add_argument('--count',type=int,default=6)
    p.add_argument('--maxiter',type=int,default=400)
    p.add_argument('--stationary-tol',type=float,default=1e-8)
    a=p.parse_args()
    print(json.dumps(run(a.case,a.n,a.L,a.count,a.maxiter,a.stationary_tol),indent=2,allow_nan=False))
