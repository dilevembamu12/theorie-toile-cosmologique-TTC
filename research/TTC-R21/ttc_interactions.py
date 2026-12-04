"""Tree-level radial threshold matching, natural units; no stable-particle assumption."""
import numpy as np

def modes(alpha,beta,lam,v):
    if not np.all(np.isfinite([alpha,beta,lam,v])) or beta<=0 or v<=0 or alpha*beta<=2*lam**2: raise ValueError('unstable vacuum')
    H=np.array([[2*alpha*v*v,2*lam*v],[2*lam*v,beta]])
    m2,O=np.linalg.eigh(H)
    C=np.zeros((2,2,2)); C[0,0,0]=6*alpha*v
    C[0,0,1]=C[0,1,0]=C[1,0,0]=2*lam
    L=np.zeros((2,2,2,2));L[0,0,0,0]=6*alpha
    return m2,O,np.einsum('abc,ai,bj,ck->ijk',C,O,O,O),np.einsum('abcd,ai,bj,ck,dl->ijkl',L,O,O,O,O)

def match(alpha,beta,lam,v,res_tol=.01):
    m2,O,C,L=modes(alpha,beta,lam,v); m=np.sqrt(m2)
    if (m2[1]-m2[0])/m2[1]<res_tol: raise ValueError('near-degenerate basis')
    eff=[]
    for i in range(2):
        den=m2-4*m2[i]
        if np.any((np.abs(den)/np.maximum(m2,4*m2[i])<res_tol)&(np.abs(C[i,i])>0)):
            eff.append(None);continue
        active=C[i,i]!=0
        eff.append(float(L[i,i,i,i]-np.sum(C[i,i,active]**2*(1/den[active]+2/m2[active]))))
    gold=m2*O[0]/v
    width=gold**2/(32*np.pi*m)
    heavy=0.
    if m[1]>2*m[0]: heavy=C[1,0,0]**2/(32*np.pi*m[1])*np.sqrt(1-4*m2[0]/m2[1])
    return dict(m2=m2.tolist(),radial_fraction=(O[0]**2).tolist(),effective=eff,g=[None if x is None else x/(8*m2[i]) for i,x in enumerate(eff)],goldstone_width=width.tolist(),heavy_to_light_width=float(heavy))

def scan():
    # beta/v^2 and mixing fraction; alpha fixed to one, v=1 unit.
    counts=[dict(repulsive=0,attractive=0,zero=0,resonant=0) for _ in range(2)];examples=[None,None]; skipped=0
    for b in np.geomspace(.05,20,81):
        for f in np.linspace(0,.95,81):
            lam=f*np.sqrt(b/2)
            try:r=match(1,b,lam,1)
            except ValueError:skipped+=1;continue
            for i,x in enumerate(r['effective']):
                key='resonant' if x is None else 'zero' if abs(x)<1e-10 else 'repulsive' if x>0 else 'attractive'
                counts[i][key]+=1
                if key=='repulsive' and examples[i] is None:examples[i]=dict(beta=float(b),lam=float(lam),**r)
    return dict(grid_size=6561,skipped=skipped,counts=counts,examples=examples,default=match(1.5,1,.5,1))
