"""R23.A07.E02: independent temporal experiments on analytic and dense eigenvectors."""
import argparse,json,pathlib,sys
import numpy as np
from scipy.linalg import expm,eigh,null_space
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_stability import stationary
from ttc_constrained import refine,constrained_ops
from ttc_spectrum import generator
from ttc_bdg_temporal import integrate,nonlinear_difference,trace
from run_localized_spectrum import CASES

def relative(y,ref):
    return float(np.max(np.linalg.norm(y-ref,axis=1)/np.maximum(np.linalg.norm(ref,axis=1),1e-300)))

def reference(gravity):
    box=Box(8,20.,.2,gravity)
    phi=np.ones((8,)*3);mu=.2
    f=np.broadcast_to(np.cos(2*np.pi*np.arange(8)/8)[:,None,None],phi.shape).ravel().copy()
    f/=np.linalg.norm(f)
    z=np.r_[f,np.zeros_like(f)]
    k2=(2*np.pi/20)**2
    J=np.array([[0,k2/2],[-(k2/2+.4-(2/k2 if gravity else 0)),0]])
    t=np.linspace(0,2,21)
    exact=np.array([np.kron(expm(ti*J)@np.array([1.,0.]),f) for ti in t])
    out=[]
    for tol in (1e-8,1e-10):
        y,meta=integrate(box,phi,mu,z,t,rtol=tol)
        out.append(dict(integrator=meta,max_relative_error=relative(y,exact)))
    return dict(experiment="uniform_jeans" if gravity else "uniform_oscillation",runs=out,
                passed=all(r["integrator"]["success"] and r["max_relative_error"]<=1e-6 for r in out))

def localized():
    # Reconstruct the growing vector from a separate dense Hermitian reduction.
    eta,M=CASES[2];box=Box(8,20.,eta)
    phi,mu,ref=refine(box,stationary(box,M).real)
    if not ref["converged"]:raise RuntimeError("stationarity gate")
    p=phi.ravel()/np.linalg.norm(phi);Q=null_space(p[None,:])
    A,B=constrained_ops(box,phi,mu)
    a=Q.T@A.matmat(Q);b=Q.T@B.matmat(Q)
    d,U=eigh((b+b.T)/2)
    if d.min()<=1e-9:raise RuntimeError("dense positivity gate")
    root=(U*np.sqrt(d))@U.T
    C=root@((a+a.T)/2)@root
    vals,V=eigh((C+C.T)/2)
    if vals[0]>=0:raise RuntimeError("no growing reference mode")
    s=float(np.sqrt(-vals[0]));x=Q@root@V[:,0];x/=np.linalg.norm(x)
    G=generator(box,phi,mu)
    lp=-(G@np.r_[x,np.zeros_like(x)])[phi.size:]
    y=s*Q@np.linalg.solve(b,Q.T@x)-p*(p@lp)/s
    z=np.r_[x,y];z/=np.linalg.norm(z)
    eigen_residual=float(np.linalg.norm(G@z-s*z))
    if eigen_residual>1e-7:raise RuntimeError("full eigenvector residual gate")
    # Archive the exact real initial vector, not merely an eigenvalue.
    np.savez_compressed("temporal-initial-vector.npz",phi=phi,z=z,mu=mu,s=s,n=8,L=20.,eta=eta,M=M)
    t=np.linspace(0,60,61);exact=np.exp(s*t)[:,None]*z
    runs=[]
    for tol in (1e-8,1e-10):
        traj,meta=integrate(box,phi,mu,z,t,rtol=tol)
        tr=trace(box,phi,z,traj)
        if not meta["success"]:raise RuntimeError(meta["message"])
        amp=np.array([v["signed_projection"] for v in tr])
        if np.any(amp<=0):raise RuntimeError("projection sign changed")
        fits=[float(np.polyfit(t[i:],np.log(amp[i:]),1)[0]) for i in (0,10,30)]
        runs.append(dict(integrator=meta,max_relative_error=relative(traj,exact),slopes=fits,
                         slope_relative_errors=[abs(v/s-1) for v in fits],trace=tr))
    # Short nonlinear cross-check: avoid interpreting long-time drift as growth.
    tn=np.linspace(0,2,11)
    tangent,meta=integrate(box,phi,mu,z,tn,rtol=1e-10)
    if not meta["success"]:raise RuntimeError(meta["message"])
    nonlinear=[]
    for eps_rel in (1e-4,1e-5,1e-6):
        for dt in (.02,.01,.005):
            q,diag=nonlinear_difference(box,phi,mu,z,tn,eps=eps_rel*np.linalg.norm(phi),dt=dt)
            nonlinear.append(dict(eps_relative=eps_rel,diagnostics=diag,max_relative_error=relative(q,tangent)))
    return dict(experiment="localized_repulsive_n8",case=2,n=8,L=20,eta=eta,M=M,mu=mu,refinement=ref,
                dense_min_B=float(d.min()),omega_squared=float(vals[0]),s=s,eigen_residual=eigen_residual,
                archived_reference_s=.05020032362103599,
                vector_file="temporal-initial-vector.npz",runs=runs,nonlinear=nonlinear,
                growth_passed=all(max(r["slope_relative_errors"])<=.01 for r in runs),
                nonlinear_scope="short-time trajectory comparison only",spectral_stability_validated=False)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--experiment",choices=["oscillation","jeans","localized"],required=True)
    a=p.parse_args()
    print(json.dumps(localized() if a.experiment=="localized" else reference(a.experiment=="jeans"),indent=2,allow_nan=False))
