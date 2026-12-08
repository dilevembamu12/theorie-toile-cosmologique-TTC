"""A05.04.B: typed discrete phase and robust availability, synthetic fixture."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Cycle:
    identity:str
    period:int
    origin:int
    version:str
    def __post_init__(self):
        if not self.identity or not self.version or type(self.period) is not int or self.period<=0 or type(self.origin) is not int:raise ValueError("invalid cycle")
    def observe(self,tick):
        if type(tick) is not int:raise ValueError("integer tick required")
        number,phase=divmod(tick-self.origin,self.period)
        return {"status":"Known","phase":phase,"cycle_number":number,"identity":self.identity,"version":self.version}

def phase_distance(cycle,a,b):
    for x in (a,b):
        if type(x) is not int or not 0<=x<cycle.period:raise ValueError("invalid phase")
    d=abs(a-b)
    return min(d,cycle.period-d)

def robust_window(cycle,possible,allowed):
    p,a=set(possible),set(allowed)
    if any(type(x) is not int or not 0<=x<cycle.period for x in p|a):raise ValueError("invalid phase")
    if not p:return "Infeasible"
    if p<=a:return "PASS"
    if not p&a:return "FAIL"
    return "Unknown"

def stage(name,stages):
    if len(set(stages))!=len(stages) or name not in stages:raise ValueError("invalid stage")
    return {"stage":name,"index":stages.index(name),"phase":{"status":"NA","value":None}}

def acquire(candidates,cycle,windows,tick):
    """Classical periodic availability gate; never grants independent permission."""
    if set(candidates)!=set(windows):raise ValueError("window coverage")
    p=cycle.observe(tick)["phase"]
    return sorted(x for x in candidates if robust_window(cycle,[p],windows[x])=="PASS")
