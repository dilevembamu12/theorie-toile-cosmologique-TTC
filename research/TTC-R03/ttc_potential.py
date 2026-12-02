"""TTC-R03: homogeneous field potential, dimensionless numerical inputs."""
from dataclasses import dataclass
import sympy as sp

x, y, t, a, b, l, v, w, h, d = sp.symbols('x y t a b l v w h d', real=True)
s = x*x+y*y
U = a*(s-v*v)**2/4+b*(t-w)**2/2+l*(t-w)*(s-h)+d*s
A = a-2*l*l/b
B = a*v*v-2*l*l*h/b-2*d
C = a*v**4/4-l*l*h*h/(2*b)
T_star = w-l*(s-h)/b
F = A*s*s/4-B*s/2+C
H = sp.hessian(U, (x,y,t))

@dataclass(frozen=True)
class Potential:
    a: float
    b: float
    l: float
    v: float
    w: float = 0
    h: float = 0
    d: float = 0

    def __post_init__(self):
        if self.v <= 0 or self.h < 0:
            raise ValueError('v must be positive and h nonnegative')

    @classmethod
    def original(cls,a,b,l,v,w=0):
        return cls(a,b,l,v,w,0,l*w)

    @classmethod
    def revised(cls,a,b,l,v,w=0):
        return cls(a,b,l,v,w,v*v,0)

    def reduced(self):
        if self.b == 0:
            raise ValueError('beta=0 requires a separate classification')
        return (self.a-2*self.l**2/self.b,
                self.a*self.v**2-2*self.l**2*self.h/self.b-2*self.d,
                self.a*self.v**4/4-self.l**2*self.h**2/(2*self.b))

    def trough(self,s):
        if self.b == 0:
            raise ValueError('beta=0')
        return self.w-self.l*(s-self.h)/self.b

    def energy(self,s,t):
        if s < 0:
            raise ValueError('s must be nonnegative')
        return (self.a*(s-self.v**2)**2/4+self.b*(t-self.w)**2/2
                +self.l*(t-self.w)*(s-self.h)+self.d*s)

    def bounded_below(self):
        if self.b < 0:
            return False
        if self.b == 0:
            return self.l == 0 and (self.a > 0 or self.a == 0 and self.d >= 0)
        aa,bb,_ = self.reduced()
        return aa > 0 or aa == 0 and bb <= 0

    def stationary(self):
        """Exact sign branches; use rational inputs near critical surfaces.

        Returns a symbolic description of stationary sets and local type.
        min/max on a manifold is non-strict; saddle includes degenerate saddles.
        The beta=0 branches cover the original and revised potentials.
        """
        if self.b == 0:
            if self.l != 0:
                if self.h > 0:
                    tt = self.w+(self.a*(self.v**2-self.h)/2-self.d)/self.l
                    return {'circle':('saddle',self.h,tt)}
                return {'axis':('split_by_B_of_T',0,None)}
            aa,bb = self.a,self.a*self.v**2-2*self.d
            if aa == 0 and bb == 0:
                return {'all':('flat',None,None)}
            sign = bb if bb != 0 else -aa
            result = {'axis':('max' if sign > 0 else 'min',0,None)}
            if aa != 0 and bb/aa > 0:
                result['cylinder'] = ('min' if aa > 0 else 'max',bb/aa,None)
            return result
        aa,bb,_ = self.reduced()
        if aa == 0 and bb == 0:
            return {'trough':('min' if self.b > 0 else 'max',None,None)}
        radial = -bb if bb != 0 else aa
        if radial*self.b > 0:
            kind = 'min' if self.b > 0 else 'max'
        else:
            kind = 'saddle'
        result = {'axis':(kind,0,self.trough(0))}
        if aa != 0 and bb/aa > 0:
            ss = bb/aa
            kind = ('min' if self.b > 0 else 'max') if aa*self.b > 0 else 'saddle'
            result['circle'] = (kind,ss,self.trough(ss))
        return result

    def barrier(self):
        """Minimum barrier from a local axis minimum to runaway (beta>0)."""
        aa,bb,_ = self.reduced()
        if not (self.b > 0 and aa < 0 and bb < 0):
            raise ValueError('No axis-to-runaway barrier in this regime')
        return -bb*bb/(4*aa)
