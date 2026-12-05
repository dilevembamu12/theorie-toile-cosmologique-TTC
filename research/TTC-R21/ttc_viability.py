"""R21.D: physical embedding of a repulsive tree-level light mode.
No claim of collective stability, abundance or observational viability.
"""
import json
from pathlib import Path
import numpy as np
from ttc_interactions import match
from ttc_tf import coupling, HBAR, HBARC, KPC, YEAR, C, G


def candidates(res_tol=.1):
    rows=[]
    for b in np.geomspace(.05,20,81):
        for f in np.linspace(0,.95,81):
            lam=f*np.sqrt(b/2)
            try:r=match(1,b,lam,1,res_tol=res_tol)
            except ValueError:continue
            if r['g'][0] is not None and r['effective'][0]>1e-10:
                Q=r['effective'][0]/8/(r['goldstone_width'][0]/np.sqrt(r['m2'][0]))
                rows.append((float(Q),float(b),float(lam)))
    return sorted(rows,reverse=True)


def embed(beta,lam,m,R,res_tol=.1):
    if not np.all(np.isfinite([m,R])) or min(m,R)<=0:raise ValueError('positive finite physical scales')
    r=match(1,beta,lam,1,res_tol=res_tol)
    if r['g'][0] is None or r['g'][0]<=0:raise ValueError('repulsive nonresonant light mode required')
    g=coupling(m,R); E=m/np.sqrt(r['m2'][0]);v=np.sqrt(r['g'][0]/g)
    p=dict(alpha=float((E/v)**2),beta=float(beta*E**2),lam=float(lam*E**2/v),v=float(v))
    # Direct reconstruction in physical units, using the original potential.
    z=match(**p,res_tol=res_tol)
    Q=z['effective'][0]/8/(z['goldstone_width'][0]/np.sqrt(z['m2'][0]))
    return dict(parameters=p,m_eV=float(np.sqrt(z['m2'][0])),g_eV_minus2=float(z['g'][0]),Q=float(Q),heavy_mass_ratio=float(np.sqrt(z['m2'][1]/z['m2'][0])),detuning=float(abs(z['m2'][1]-4*z['m2'][0])/max(z['m2'][1],4*z['m2'][0])),lambda_eff=float(z['effective'][0]),width_eV=float(z['goldstone_width'][0]),lifetime_years=float(HBAR/z['goldstone_width'][0]/YEAR),radial_fraction=float(z['radial_fraction'][0]))


def central_diagnostics(M,R,m,v):
    rho=np.pi*M/(4*R**3)*1.98847e30/KPC**3 # kg/m3
    energy=rho*(C*1000)**2/1.602176634e-19*HBARC**3 # eV^4
    amp=np.sqrt(2*energy)/m
    return dict(amplitude_over_v=float(amp/v),compactness=float(G*M/R/C**2),contact_cs2_over_c2=float(G*M/R/C**2),quantum_to_contact=float((HBARC/(m*R*KPC))**2/(2*G*M/R/C**2)))


def run():
    tf=json.loads((Path(__file__).parent/'tf-benchmark.json').read_text())['5.0'];m=tf['m_eV'];R=tf['R_kpc']
    rows=candidates();Q,b,l=rows[0];x=embed(b,l,m,R)
    return dict(grid_size=6561,repulsive_candidates=len(rows),resonance_filter=.1,reference_beta=b,reference_lam=l,embedding=x,galaxies={k:central_diagnostics(d['M_sun'],R,m,x['parameters']['v']) for k,d in tf['galaxies'].items()},R_kpc=R,heldout_score=tf['heldout_score'],galaxy_rejected=tf['rejected'],collective_stability_validated=False,abundance_validated=False,observationally_viable=False)

if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
