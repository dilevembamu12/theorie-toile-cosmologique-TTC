"""R23.A05.B: refined profiles and constrained curvature, not full BdG."""
import json,sys,pathlib
import numpy as np
from scipy.sparse.linalg import ArpackNoConvergence
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_stability import stationary
from ttc_constrained import refine,curvature,translation_residuals,symmetric_dense
from run_localized_spectrum import CASES
from ttc_spectrum import diagnostics

def run_case(case,n=24):
    eta,M=CASES[case]
    b=Box(n,20.,eta)
    raw=stationary(b,M)
    if np.linalg.norm(raw.imag)>1e-10*np.linalg.norm(raw): raise ValueError("complex background")
    p=raw.real
    q,mu,ref=refine(b,p)
    out=dict(case=case,eta=eta,M=M,n=n,L=20.,refinement=ref,mu=mu,
             mass_error=abs(b.mass(q)/M-1),initial_energy=b.diagnostics(p)['E'],
             final_energy=b.diagnostics(q)['E'],diagnostics=diagnostics(b,q,mu),
             translation_residuals=translation_residuals(b,q,mu),
             spectral_stability_validated=False)
    try:
        out['curvature']=curvature(b,q,mu,count=6)
        out['curvature_status']='converged_partial'
    except ArpackNoConvergence:
        out['curvature_status']='nonconverged'
    if n==8:
        try:
            w2=symmetric_dense(b,q,mu)
            out['dense_omega_squared_lowest']=w2[:6].tolist()
        except ValueError as e:
            out['dense_gate']=str(e)
    return out

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--case',type=int,choices=range(3),required=True)
    ap.add_argument('--n',type=int,choices=[8,16,24,32],default=24)
    args=ap.parse_args()
    print(json.dumps(run_case(args.case,args.n),indent=2,allow_nan=False))
