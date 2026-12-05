"""R23.A04: reproduce R22 backgrounds, inspect partial spectrum; never certify stability."""
import pathlib,sys,json
import numpy as np
from scipy.sparse.linalg import ArpackNoConvergence
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'TTC-R22'))
from ttc_dynamics import Box
from ttc_stability import stationary,residual
from ttc_spectrum import generator,diagnostics,eigenpairs

CASES=[(-.2,1.7553105945),(0.,2.0622374647),(1.,4.8376647319)]
def inspect(eta,M,n=24,L=20.,steps=500,dt=.08,count=6,maxiter=300):
    box=Box(n,L,eta)
    p=stationary(box,M,steps,dt)
    imag=float(np.linalg.norm(p.imag)/np.linalg.norm(p))
    if imag>1e-10: raise ValueError("background not real")
    phi=p.real
    r,mu=residual(box,phi)
    op=generator(box,phi,mu)
    row=dict(eta=eta,M=M,n=n,L=L,steps=steps,dt=dt,mu=mu,
             mass=box.mass(phi),imaginary_fraction=imag,**diagnostics(box,phi,mu),
             spectral_stability_validated=False)
    try:
        vals,vecs,errors=eigenpairs(op,count=count,tol=1e-8,maxiter=maxiter)
        status="converged_partial"
    except ArpackNoConvergence as exc:
        vals=exc.eigenvalues
        vecs=exc.eigenvectors
        errors=[np.linalg.norm(op@v-s*v)/np.linalg.norm(v) for s,v in zip(vals,vecs.T)] if vecs is not None else []
        status="nonconverged"
    row["status"]=status
    row["modes"]=[dict(real=float(s.real),imag=float(s.imag),residual=float(e),
                       mass_overlap=float(abs(np.vdot(phi.ravel(),v[:phi.size]))/(np.linalg.norm(phi)*np.linalg.norm(v))))
                  for s,v,e in zip(vals,vecs.T,errors)] if vecs is not None else []
    row["max_sampled_real"]=max((m["real"] for m in row["modes"]),default=None)
    return row

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--n",type=int,default=24)
    ap.add_argument("--maxiter",type=int,default=300)
    args=ap.parse_args()
    print(json.dumps({"cases":[inspect(e,m,n=args.n,maxiter=args.maxiter) for e,m in CASES],
                      "spectral_stability_validated":False},indent=2,allow_nan=False))
