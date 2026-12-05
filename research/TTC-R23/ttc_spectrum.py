"""R23.A03: real GPP generator with complex-linear eigensolver extension."""
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigs
from ttc_perturbations import operators, residual

def generator(box, phi, mu):
    phi=np.asarray(phi)
    n=box.n**3
    shape=(box.n,)*3
    # Validate before constructing the operator.
    operators(box,phi,mu,np.zeros(shape),np.zeros(shape))
    phi=phi.copy()
    def real_action(z):
        a,b=z[:n].reshape(shape),z[n:].reshape(shape)
        lp,lm=operators(box,phi,mu,a,b)
        return np.concatenate((lm.ravel(),-lp.ravel()))
    def action(z):
        z=np.asarray(z).reshape(-1)
        if np.iscomplexobj(z):
            return real_action(z.real)+1j*real_action(z.imag)
        return real_action(z)
    return LinearOperator((2*n,2*n),matvec=action,dtype=np.float64)

def dense_matrix(op, max_dimension=1024):
    n=op.shape[0]
    if n>max_dimension:
        raise ValueError("dense dimension cap exceeded")
    return op.matmat(np.eye(n))

def eigenpairs(op, count=6, tol=1e-9, maxiter=3000):
    """Rightmost partial spectrum; nonconvergence propagates, never certifies stability."""
    if not 0<count<op.shape[0]-1:
        raise ValueError("invalid eigenpair count")
    v0=np.random.default_rng(23).normal(size=op.shape[0])
    vals,vecs=eigs(op,k=count,which="LR",tol=tol,maxiter=maxiter,v0=v0)
    order=np.argsort(-vals.real)
    vals,vecs=vals[order],vecs[:,order]
    errors=np.array([np.linalg.norm(op@v-s*v)/np.linalg.norm(v)
                     for s,v in zip(vals,vecs.T)])
    return vals,vecs,errors

def diagnostics(box,phi,mu):
    op=generator(box,phi,mu)
    p=np.asarray(phi).ravel()
    norm=np.linalg.norm(p)
    if norm==0: raise ValueError("zero background")
    phase=np.concatenate((np.zeros_like(p),p))
    return dict(stationary_residual=float(np.linalg.norm(residual(box,phi,mu))/norm),
                phase_residual=float(np.linalg.norm(op@phase)/norm),
                dimension=op.shape[0])

def uniform_spectrum(box,c):
    """Full discrete reference spectrum including the separate k=0 sector."""
    k2=box.k2.ravel()
    w2=k2*k2/4+box.eta*c*c*k2
    if box.gravity: w2=w2-(k2>0)*c*c
    roots=np.sqrt(-w2.astype(complex))
    return np.concatenate((roots,-roots))
