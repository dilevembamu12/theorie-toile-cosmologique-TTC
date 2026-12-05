"""R22.E: coherent packet superpositions, periodic pilot; not isolated halos."""
import numpy as np
import json
from scipy.fft import fftn,ifftn
from ttc_dynamics import Box
from ttc_collapse import observe

def initial(b,kind,seed=42):
    rng=np.random.default_rng(seed); x=(np.arange(b.n)-b.n//2)*b.dx
    xyz=np.meshgrid(x,x,x,indexing='ij',sparse=True)
    if kind in ('pair','opposite','orbit'):
        centers=[(-4,0,0),(4,0,0)]; phases=[0,np.pi if kind=='opposite' else 0]; velocities=[(.35,0,0),(-.35,0,0)] if kind!='orbit' else [(0,.35,0),(0,-.35,0)]
    elif kind in ('four','eight'):
        centers=[(i*3,j*3,k*3) for i in [-1,1] for j in [-1,1] for k in [-1,1]]; centers=centers if kind=='eight' else centers[::2]; phases=rng.uniform(0,2*np.pi,len(centers));velocities=[(0,0,0)]*len(centers)
    elif kind=='diffuse':
        noise=ifftn(fftn(rng.normal(size=(b.n,)*3))*np.exp(-b.k2/2)).real
        p=np.exp(-b.r2/32)*(1+.2*noise/noise.std());return p.astype(complex)*np.sqrt(8/b.mass(p))
    else:raise ValueError('unknown initial state')
    p=np.zeros((b.n,)*3,complex)
    for c,a,v in zip(centers,phases,velocities):
        d=[(z-q+b.L/2)%b.L-b.L/2 for z,q in zip(xyz,c)]
        p+=np.exp(-sum(z*z for z in d)/8+1j*(a+sum(z*u for z,u in zip(d,v))))
    return p*np.sqrt(8/b.mass(p))

def diagnostics(b,p):
    a=observe(b,p);d=abs(p)**2;idx=np.unravel_index(d.argmax(),d.shape);x=(np.arange(b.n)-b.n//2)*b.dx
    r2=sum(((z-x[i]+b.L/2)%b.L-b.L/2)**2 for z,i in zip(np.meshgrid(x,x,x,indexing='ij',sparse=True),idx))
    a['peak_core_fraction']=float(b.dv*d[r2<=4].sum()/a['mass']);a['peak_shell_fraction']=float(b.dv*d[(r2>4)&(r2<=36)].sum()/a['mass']);return a

def trial(kind,n=32,dt=.04,T=12,seed=42,gravity=True):
    b=Box(n,24,1.,gravity);p=initial(b,kind,seed);steps=int(np.ceil(T/dt));h=T/steps;kin=np.exp(-.5j*h*b.k2)
    def kick(p):
        d=abs(p)**2;v=ifftn(b.inv*fftn(d,workers=2),workers=2).real if gravity else 0
        return np.exp(-.5j*h*(v+d))
    rows=[dict(t=0.,**diagnostics(b,p))];q=kick(p)
    for i in range(steps):
        p=ifftn(kin*fftn(p*q,workers=2),workers=2);q=kick(p);p*=q
        if (i+1)%max(1,steps//24)==0 or i+1==steps:rows.append(dict(t=(i+1)*h,**diagnostics(b,p)))
    a=rows[0];late=[r for r in rows if r['t']>=T/2];return dict(kind=kind,n=n,dt=h,T=T,seed=seed,gravity=gravity,rows=rows,mass_error=max(abs(r['mass']/a['mass']-1) for r in rows),energy_error=max(abs(r['E']-a['E'])/max(abs(a['E']),1e-15) for r in rows),high_k=max(r['high_k_fraction'] for r in rows),late_core=[min(r['peak_core_fraction'] for r in late),max(r['peak_core_fraction'] for r in late)],halo_validated=False)

if __name__=='__main__':
    from pathlib import Path
    cases=[trial(k) for k in ['pair','opposite','four','eight','diffuse','orbit']]+[trial('eight',gravity=False),trial('eight',48,.02),trial('eight',seed=43)]
    Path('multimode-benchmark.json').write_text(json.dumps(dict(cases=cases,halo_validated=False),indent=2,allow_nan=False)+'\n')
