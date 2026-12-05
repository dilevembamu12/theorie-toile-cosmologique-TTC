"""Resource-measured wrapper for future R23 BdG runs (Linux).
Does not alter the solver, stationary gates, or existing workflow runs.
"""
import argparse,json,resource,time,platform,sys
import numpy as np
import scipy
from run_bdg_benchmark import run

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--case",type=int,choices=range(3),required=True)
    p.add_argument("--n",type=int,required=True)
    p.add_argument("--L",type=float,required=True)
    p.add_argument("--stationary-tol",type=float,default=1e-11)
    p.add_argument("--maxiter",type=int,default=400)
    a=p.parse_args()
    if sys.platform!="linux":raise RuntimeError("Linux required for ru_maxrss units")
    if a.n<8 or a.L<=0:raise ValueError("invalid grid")
    start=time.perf_counter()
    before=resource.getrusage(resource.RUSAGE_SELF)
    out=run(a.case,a.n,a.L,maxiter=a.maxiter,stationary_tol=a.stationary_tol)
    after=resource.getrusage(resource.RUSAGE_SELF)
    out["stationary_tol"]=a.stationary_tol
    out["resources"]=dict(wall_seconds=time.perf_counter()-start,
        user_cpu_seconds=after.ru_utime-before.ru_utime,
        system_cpu_seconds=after.ru_stime-before.ru_stime,
        peak_rss_kib=after.ru_maxrss,peak_rss_mib=after.ru_maxrss/1024,
        rss_scope="process lifetime high-water mark, includes imports and background",
        platform=platform.platform(),python=platform.python_version(),
        numpy=np.__version__,scipy=scipy.__version__)
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__=="__main__":main()
