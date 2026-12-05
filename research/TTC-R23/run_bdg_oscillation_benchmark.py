"""R23.A07.E04: localized oscillation, direct time-domain phase measurement."""
import argparse,json,pathlib,sys
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_stability import stationary
from ttc_constrained import refine
from ttc_bdg_generalized import solve
from ttc_bdg_temporal import integrate,nonlinear_difference
from ttc_spectrum import generator
from run_localized_spectrum import CASES

REFERENCES=(.23873517204603942,.27576872626784166,.4049158507541836)

def phase_diagnostics(t,trajectory,vector):
    # Re(exp(i omega t) v)=Re(v) cos(omega t)-Im(v) sin(omega t).
    # Fit phase from the measured real trajectory, not the predicted frequency.
    basis=np.column_stack((vector.real,-vector.imag))
    if np.linalg.cond(basis)>1e6:raise ValueError("ill-conditioned oscillation basis")
    coeff=trajectory@np.linalg.pinv(basis).T
    phase=np.unwrap(np.arctan2(coeff[:,1],coeff[:,0]))
    norms=np.maximum(np.linalg.norm(trajectory,axis=1),1e-300)
    leakage=np.linalg.norm(trajectory-coeff@basis.T,axis=1)/norms
    slopes=[float(np.polyfit(t[i:],phase[i:],1)[0]) for i in (0,len(t)//5,2*len(t)//5)]
    return dict(slopes=slopes,phase=phase.tolist(),coefficients=coeff.tolist(),
                max_leakage=float(max(leakage)),max_amplitude_error=float(max(abs(np.linalg.norm(coeff,axis=1)-1))))

def run(case):
    n=32;L=20.;eta,M=CASES[case];box=Box(n,L,eta)
    raw=stationary(box,M)
    if np.linalg.norm(raw.imag)>1e-10*np.linalg.norm(raw):raise RuntimeError("complex background")
    phi,mu,ref=refine(box,raw.real,tol=1e-11,maxiter=6000)
    if not ref["converged"]:raise RuntimeError("stationarity gate")
    candidates=[]
    def sink(index,row,z):
        if row["omega_squared"]>0 and row["sign_resolved"] and row["translation_overlap"]<1e-3:
            candidates.append((index,row,z.copy()))
    spectral=solve(box,phi,mu,stationary_tol=1e-11,mode_sink=sink)
    if not candidates:raise RuntimeError("no accepted nontranslation oscillation")
    index,row,v=min(candidates,key=lambda x:x[1]["omega_squared"])
    omega=row["s_imag"]
    # Choose a global phase maximizing the real quadrature, then normalize it.
    v=v*np.exp(-.5j*np.angle(np.dot(v,v)))
    v=v/np.linalg.norm(v.real)
    z=v.real.copy()
    residual=float(np.linalg.norm(generator(box,phi,mu)@v-1j*omega*v)/np.linalg.norm(v))
    if residual>1e-7:raise RuntimeError("full eigenvector residual gate")
    np.savez_compressed("oscillation-vector.npz",phi=phi,v=v,z=z,mu=mu,n=n,L=L,eta=eta,M=M,omega=omega)
    t=np.linspace(0,5*2*np.pi/omega,251)
    exact=np.real(np.exp(1j*omega*t[:,None])*v)
    runs=[]
    for tol in (1e-8,1e-10):
        y,meta=integrate(box,phi,mu,z,t,rtol=tol)
        if not meta["success"]:raise RuntimeError(meta["message"])
        phase=phase_diagnostics(t,y,v)
        errors=[abs(w/omega-1) for w in phase["slopes"]]
        runs.append(dict(integrator=meta,phase=phase,frequency_relative_errors=errors,
                         max_trajectory_error=float(max(np.linalg.norm(y-exact,axis=1)/np.linalg.norm(exact,axis=1)))))
    tn=np.linspace(0,.2,5)
    tangent,meta=integrate(box,phi,mu,z,tn,rtol=1e-10)
    if not meta["success"]:raise RuntimeError(meta["message"])
    nonlinear=[]
    for eps in (1e-4,1e-5,1e-6):
        for dt in (.02,.01,.005):
            q,diag=nonlinear_difference(box,phi,mu,z,tn,eps=eps*np.linalg.norm(phi),dt=dt)
            nonlinear.append(dict(eps_relative=eps,diagnostics=diag,
                max_relative_error=float(max(np.linalg.norm(q-tangent,axis=1)/np.linalg.norm(tangent,axis=1)))))
    return dict(experiment="localized_oscillation",case=case,n=n,L=L,eta=eta,M=M,mu=mu,
                refinement=ref,mode_index=index+1,mode=row,omega=omega,archived_reference=REFERENCES[case],
                reference_relative_error=abs(omega/REFERENCES[case]-1),eigen_residual=residual,
                periods=5,runs=runs,nonlinear=nonlinear,
                frequency_passed=all(max(r["frequency_relative_errors"])<=.01 for r in runs),
                spectral_stability_validated=False)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--case",type=int,choices=range(3),required=True)
    print(json.dumps(run(p.parse_args().case),indent=2,allow_nan=False))
