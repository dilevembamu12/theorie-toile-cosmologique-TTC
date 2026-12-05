"""R23.A07.A: conditional, matrix-free generalized BdG eigenproblem.
Numerical positivity screening is not a certified lower spectral bound.
No translations are removed; only the mass/phase quotient is used.
"""
import numpy as np
from scipy.sparse.linalg import LinearOperator, lobpcg, cg
from ttc_constrained import constrained_ops
from ttc_perturbations import residual
from ttc_spectrum import generator
from ttc_translation import translation_basis

def solve(box,phi,mu,count=6,tol=1e-8,maxiter=400,
          stationary_tol=1e-8,positive_tol=1e-7,oversample=6,mode_sink=None):
    phi=np.asarray(phi)
    if not np.isrealobj(phi) or phi.shape!=(box.n,)*3 or not np.isfinite(phi).all():
        raise ValueError("invalid real background")
    p=phi.ravel().astype(float)
    if np.linalg.norm(p)==0 or not 0<count or oversample<2 or 5*(count+oversample)>p.size-1:
        raise ValueError("invalid mass or block size")
    p/=np.linalg.norm(p)
    stat=float(np.linalg.norm(residual(box,phi,mu))/np.linalg.norm(phi))
    report=dict(stationary_residual=stat,dimension=2*p.size,
                spectral_stability_validated=False,modes=[])
    if stat>stationary_tol:
        return dict(report,status="stationary_gate_failed")
    A,B=constrained_ops(box,phi,mu)
    Y=p[:,None]
    def project(x):
        x=np.asarray(x).reshape(-1)
        return x-p*np.dot(p,x)
    def precondition(x):
        x=np.asarray(x).reshape(-1)
        q=project(x)
        z=np.fft.ifftn(np.fft.fftn(q.reshape(phi.shape))/(1+.5*box.k2)).real.ravel()
        return project(z)+p*np.dot(p,x)
    P=LinearOperator(B.shape,matvec=precondition,dtype=float)
    rng=np.random.default_rng(2307)
    # Block positivity screen: approximate minimum and residual, not a proof.
    d,U=lobpcg(B,rng.normal(size=(p.size,6)),Y=Y,M=P,largest=False,
               tol=tol,maxiter=maxiter)
    ix=np.argsort(d)[:3];d,U=d[ix],U[:,ix]
    errors=[float(np.linalg.norm(B@u-v*u)) for v,u in zip(d,U.T)]
    report["positivity_screen"]=dict(values=d.tolist(),residuals=errors,
        passed=bool(min(d)-max(errors)>positive_tol and max(errors)<=10*tol),
        certified=False)
    if not report["positivity_screen"]["passed"]:
        return dict(report,status="positivity_screen_failed")
    # Lift B on the excluded phase direction, then invert by preconditioned CG.
    cg_stats=dict(calls=0,max_relative_residual=0.)
    def inverse(x):
        x=np.asarray(x).reshape(-1)
        z,info=cg(B,x,M=P,rtol=min(1e-11,tol/1000),atol=0.,maxiter=2000)
        err=float(np.linalg.norm(B@z-x)/max(np.linalg.norm(x),1e-300))
        cg_stats["calls"]+=1
        cg_stats["max_relative_residual"]=max(cg_stats["max_relative_residual"],err)
        if info!=0 or err>min(1e-9,tol/10):
            raise RuntimeError("B inverse did not converge")
        return z
    W=LinearOperator(B.shape,matvec=inverse,dtype=float)
    try:
        # Generalized Hermitian Ritz problem A a = omega^2 W a.
        # Oversampling reduces loss of boundary degeneracies.
        block=count+oversample
        vals,V=lobpcg(A,rng.normal(size=(p.size,block)),B=W,M=P,Y=Y,
                     largest=False,tol=tol,maxiter=maxiter)
        order=np.argsort(vals)[:count]
        G=generator(box,phi,mu)
        T=translation_basis(box,phi)
        report['translation_rank']=T.shape[1]
        for j in order:
            w2=float(vals[j]);a=project(V[:,j]);a/=np.linalg.norm(a)
            wa=inverse(a)
            err=float(np.linalg.norm(A@a-w2*wa))
            s=complex(np.sqrt(complex(-w2)))
            row=dict(omega_squared=w2,s_real=s.real,s_imag=s.imag,
                     generalized_residual=err,mass_overlap=float(abs(p@a)),
                     full_residual=None,accepted=False,
                     translation_overlap=float(np.linalg.norm(T.T@a)**2),
                     sign_resolved=False)
            # Avoid division at unresolved zero. Restore the phase component
            # of b using the unprojected second BdG equation.
            if abs(s)>1e-6:
                aa=np.r_[a,np.zeros_like(a)]
                full_lp=-(G@aa)[p.size:]
                b=s*wa-p*(p@full_lp)/s
                z=np.r_[a,b]
                full=float(np.linalg.norm(G@z-s*z)/np.linalg.norm(z))
                row["full_residual"]=full
                # Residual-based heuristic only, not a certified eigenvalue enclosure.
                row['sign_resolved']=bool(abs(w2)>10*err/max(np.linalg.norm(wa),1e-300))
                row["accepted"]=bool(err<=10*tol and full<=10*tol
                                     and abs(p@a)<=1e-8)
                if mode_sink is not None and row["accepted"]:
                    mode_sink(len(report["modes"]), row.copy(), z/np.linalg.norm(z))
            report["modes"].append(row)
        report["status"]="computed_partial"
    except (RuntimeError,ValueError,np.linalg.LinAlgError) as e:
        report["status"]="solver_failed"
        report["error"]=str(e)
    report["inverse_diagnostics"]=cg_stats
    return report
