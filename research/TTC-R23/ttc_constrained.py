"""R23.A05: constrained relaxation and conditional symmetric spectral reduction."""
import numpy as np
from scipy.linalg import null_space, eigh
from scipy.sparse.linalg import LinearOperator, eigsh, lobpcg
from ttc_perturbations import kinetic, operators

def project(p,x):
    return x-p*(np.vdot(p,x)/np.vdot(p,p))

def refine(box,phi,tol=1e-8,maxiter=4000):
    """Normalized preconditioned gradient descent with energy backtracking."""
    p=np.asarray(phi,dtype=float).copy()
    norm=np.linalg.norm(p)
    if norm==0 or not np.isfinite(p).all(): raise ValueError("invalid background")
    def state(q):
        d=q*q
        h=kinetic(box,q).real+(box.potential(d)+box.eta*d)*q
        mu=float(np.vdot(q,h)/np.vdot(q,q))
        return mu,h-mu*q
    def energy(q): return box.diagnostics(q)['E']
    e=energy(p); initial=None
    for i in range(maxiter+1):
        mu,r=state(p); err=float(np.linalg.norm(r)/norm)
        if initial is None: initial=err
        if err<=tol or i==maxiter: break
        d=project(p,np.fft.ifftn(np.fft.fftn(r)/(1+.5*box.k2)).real)
        slope=2*box.dv*float(np.vdot(r,d))
        if slope<=0: break
        step=1.
        for _ in range(30):
            q=p-step*d; q*=norm/np.linalg.norm(q)
            en=energy(q)
            if en<=e-1e-4*step*slope+8*np.finfo(float).eps*max(1.,abs(e)):
                p,e=q,en;break
            step*=.5
        else: break
    return p,mu,dict(initial_residual=initial,residual=err,iterations=i,converged=err<=tol)

def constrained_ops(box,phi,mu):
    p=np.asarray(phi,dtype=float).ravel()
    n=p.size; shape=phi.shape
    def action(x,plus):
        x=project(p,np.asarray(x).ravel()).reshape(shape)
        lp,lm=operators(box,phi,mu,x,x)
        return project(p,(lp if plus else lm).ravel())
    # Add a positive artificial eigenvalue on the excluded direction so eigsh
    # does not mistake the projected null direction for a physical mode.
    def lifted(x,plus):
        x=np.asarray(x).reshape(-1)
        return action(x,plus)+(x-project(p,x))
    return (LinearOperator((n,n),matvec=lambda x:lifted(x,True),dtype=float),
            LinearOperator((n,n),matvec=lambda x:lifted(x,False),dtype=float))

def curvature(box,phi,mu,count=6,tol=1e-8,maxiter=3000):
    """Lowest constrained L+ and L- eigenvalues; not the BdG frequencies."""
    lp,lm=constrained_ops(box,phi,mu)
    p=phi.ravel(); out={}
    for name,op in [('plus',lp),('minus',lm)]:
        X=np.random.default_rng(23).normal(size=(p.size,count))
        Y=(p/np.linalg.norm(p))[:,None]
        vals,vecs=lobpcg(op,X,Y=Y,largest=False,tol=tol,maxiter=maxiter)
        order=np.argsort(vals); vals,vecs=vals[order],vecs[:,order]
        if max(np.linalg.norm(op@z-v*z) for v,z in zip(vals,vecs.T))>10*tol:
            raise RuntimeError('constrained block eigensolver residual exceeds tolerance')
        out[name]=[dict(value=float(v),residual=float(np.linalg.norm(op@z-v*z)),
                        mass_overlap=float(abs(np.vdot(p,z))/np.linalg.norm(p)))
                   for v,z in zip(vals,vecs.T)]
    return out

def symmetric_dense(box,phi,mu,cap=512,positive_tol=1e-9):
    """On mass tangent, if B=L- >0, eigenvalues of B^1/2 A B^1/2 are omega^2."""
    p=phi.ravel(); n=p.size
    if n>cap: raise ValueError("dense cap")
    Q=null_space(p[None,:])
    lp,lm=constrained_ops(box,phi,mu)
    A=Q.T@lp.matmat(Q); B=Q.T@lm.matmat(Q)
    A=(A+A.T)/2; B=(B+B.T)/2
    d,V=eigh(B)
    if d.min()<=positive_tol: raise ValueError("Lminus not strictly positive on tangent")
    root=(V*np.sqrt(d))@V.T
    C=root@A@root
    return eigh((C+C.T)/2,eigvals_only=True)

def translation_residuals(box,phi,mu):
    """Discrete derivative probes, not exact symmetry claims (aliasing possible)."""
    p=phi.ravel(); n=box.n; k=2*np.pi*np.fft.fftfreq(n,box.dx)
    out=[]
    for axis in range(3):
        shape=[1,1,1];shape[axis]=n
        d=np.fft.ifftn(1j*k.reshape(shape)*np.fft.fftn(phi)).real
        lp,_=operators(box,phi,mu,d,d)
        norm=np.linalg.norm(d)
        out.append(None if norm<1e-12 else float(np.linalg.norm(lp)/norm))
    return out
