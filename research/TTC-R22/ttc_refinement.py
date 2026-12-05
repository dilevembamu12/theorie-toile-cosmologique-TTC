"""R22.D.2: periodic GPP refinement with equivalent cached Strang steps."""
import json
from pathlib import Path
import numpy as np
from scipy.fft import fftn, ifftn
from ttc_dynamics import Box
from ttc_collapse import observe

def fast_trial(n=32,L=24.,T=8.,dt=.04,eta=1.):
    if min(T,dt)<=0 or not np.isfinite([T,dt]).all():raise ValueError('invalid time')
    b=Box(n,L,eta); p=b.gaussian(8.,4.); steps=int(np.ceil(T/dt)); h=T/steps
    kinetic=np.exp(-.5j*h*b.k2)
    def kick(p):
        d=abs(p)**2
        return np.exp(-.5j*h*(ifftn(b.inv*fftn(d,workers=2),workers=2).real+eta*d))
    rows=[dict(t=0.,**observe(b,p))]; q=kick(p)
    for i in range(steps):
        p=ifftn(kinetic*fftn(p*q,workers=2),workers=2); q=kick(p); p*=q
        if (i+1)%max(1,steps//40)==0 or i+1==steps:rows.append(dict(t=(i+1)*h,**observe(b,p)))
    a=rows[0]
    return dict(n=n,L=L,T=T,dt=h,eta=eta,rows=rows,max_mass_error=max(abs(r['mass']/a['mass']-1) for r in rows),max_energy_error=max(abs(r['E']-a['E'])/abs(a['E']) for r in rows),max_high_k_fraction=max(r['high_k_fraction'] for r in rows))

CASES={'base':(32,24,8,.04),'time':(32,24,8,.02),'space':(48,24,8,.04),'joint':(48,24,8,.02),'box':(48,36,8,.04),'long':(32,24,24,.04),'long_refined':(48,24,24,.04)}

def summarize(cases):
    a=cases['base']['rows'][-1]
    comparisons={k:{v:abs(cases[k]['rows'][-1][v]/a[v]-1) for v in ['rms_radius','peak_density','core_fraction']} for k in ['time','space','joint','box'] if k in cases}
    late={}
    for k in ['long','long_refined']:
        if k in cases:
            rows=[r for r in cases[k]['rows'] if r['t']>=12];late[k]={v:[min(r[v] for r in rows),max(r[v] for r in rows)] for v in ['rms_radius','core_fraction','peak_density']}
    return dict(cases=cases,relative_differences=comparisons,late_ranges=late,isolated_binding_validated=False,asymptotic_relaxation_validated=False,halo_formation_validated=False)

if __name__=='__main__':
    import sys
    folder=Path(__file__).parent
    for key in sys.argv[1:] or CASES:
        result=fast_trial(*CASES[key]); (folder/('refinement-'+key+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(key,result['rows'][-1]['rms_radius'],flush=True)
    cases={key:json.loads((folder/('refinement-'+key+'.json')).read_text()) for key in CASES if (folder/('refinement-'+key+'.json')).exists()}
    if 'base' in cases:(folder/'refinement-benchmark.json').write_text(json.dumps(summarize(cases),indent=2,allow_nan=False)+'\n')
