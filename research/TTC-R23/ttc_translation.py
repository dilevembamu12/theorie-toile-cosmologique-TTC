"""R23.A06: translation subspace diagnostics; no automatic stability claim."""
import numpy as np
from scipy.sparse.linalg import LinearOperator,lobpcg
from ttc_constrained import constrained_ops,project

def translation_basis(box,phi,rank_tol=1e-10):
    p=phi.ravel()
    k=2*np.pi*np.fft.fftfreq(box.n,box.dx)
    cols=[]
    for axis in range(3):
        shape=[1,1,1];shape[axis]=box.n
        d=np.fft.ifftn(1j*k.reshape(shape)*np.fft.fftn(phi)).real.ravel()
        cols.append(project(p,d))
    U,s,_=np.linalg.svd(np.column_stack(cols),full_matrices=False)
    return U[:,s>rank_tol*max(1.,s[0])]

def analyze(box,phi,mu,count=6,tol=1e-8,maxiter=3000,exclude=False):
    p=phi.ravel();p=p/np.linalg.norm(p)
    T=translation_basis(box,phi)
    A,B=constrained_ops(box,phi,mu)
    Y=np.column_stack((p,T)) if exclude else p[:,None]
    # Compression is a diagnostic, not an invariant quotient unless leakage vanishes.
    def action(x):
        x=np.asarray(x).reshape(-1)
        q=x-Y@(Y.T@x)
        y=A@q
        return y-Y@(Y.T@y)+Y@(Y.T@x)
    op=LinearOperator(A.shape,matvec=action,dtype=float)
    X=np.random.default_rng(23).normal(size=(p.size,count))
    def precondition(x):
        x=np.asarray(x).reshape(-1)
        q=x-Y@(Y.T@x)
        z=np.fft.ifftn(np.fft.fftn(q.reshape(phi.shape))/(1+.5*box.k2)).real.ravel()
        return z-Y@(Y.T@z)+Y@(Y.T@x)
    M=LinearOperator(A.shape,matvec=precondition,dtype=float)
    vals,V=lobpcg(op,X,Y=Y,M=M,largest=False,tol=tol,maxiter=maxiter)
    order=np.argsort(vals); vals,V=vals[order],V[:,order]
    rows=[]
    for v,z in zip(vals,V.T):
        err=float(np.linalg.norm(op@z-v*z))
        rows.append(dict(value=float(v),projected_residual=err,
                         full_residual=float(np.linalg.norm(A@z-v*z)),
                         translation_overlap=float(np.linalg.norm(T.T@z)**2),
                         mass_overlap=float(abs(p@z)),
                         accepted=bool(err<=10*tol and abs(p@z)<=1e-8 and (not exclude or np.linalg.norm(T.T@z)<=1e-8))))
    return dict(rank=T.shape[1],translation_residuals=[float(np.linalg.norm(A@t)) for t in T.T],
                leakage=float(np.linalg.norm(A.matmat(T)-T@(T.T@A.matmat(T)))) if T.shape[1] else 0.,
                excluded=exclude,modes=rows,all_modes_accepted=all(r['accepted'] for r in rows),
                spectral_stability_validated=False)
