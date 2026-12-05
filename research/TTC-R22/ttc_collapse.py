"""R22.D: cold collapse in a mean-subtracted periodic box, not an isolated halo."""
import json
import numpy as np
from ttc_dynamics import Box

def observe(b,p):
    d=abs(p)**2; a=b.diagnostics(p); M=a['mass']; power=abs(np.fft.fftn(p))**2
    a['core_fraction']=float(b.dv*d[b.r2<=4].sum()/M)
    a['outer_fraction']=float(b.dv*d[b.r2>(b.L/3)**2].sum()/M)
    a['high_k_fraction']=float(power[b.k2>(np.pi/(2*b.dx))**2].sum()/power.sum())
    return a

def trial(eta=0.,n=32,L=24.,M=8.,width=4.,T=8.,dt=.04,gravity=True):
    if T<=0 or dt<=0 or not np.isfinite([T,dt]).all():raise ValueError('positive finite time')
    b=Box(n,L,eta,gravity); p=b.gaussian(M,width); steps=int(np.ceil(T/dt)); h=T/steps
    rows=[dict(t=0.,**observe(b,p))]
    for i in range(steps):
        p=b.step(p,h)
        if (i+1)%max(1,steps//20)==0 or i+1==steps:rows.append(dict(t=(i+1)*h,**observe(b,p)))
    a=rows[0]
    return dict(eta=eta,n=n,L=L,M=M,width=width,T=T,dt=h,gravity=gravity,rows=rows,
        max_mass_error=max(abs(r['mass']/a['mass']-1) for r in rows),
        max_energy_error=max(abs(r['E']-a['E'])/max(abs(a['E']),1e-15) for r in rows),
        min_radius=min(r['rms_radius'] for r in rows),peak_density_ratio=max(r['peak_density'] for r in rows)/a['peak_density'],
        max_high_k_fraction=max(r['high_k_fraction'] for r in rows),halo_formation_validated=False)

def run():
    cases=[trial(e) for e in [-.2,0.,1.]]+[trial(gravity=False)]
    checks=[trial(n=48),trial(dt=.02),trial(n=48,L=36.)]
    return dict(cases=cases,refinements=checks,isolated_binding_validated=False,relaxation_validated=False,halo_formation_validated=False)
if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
