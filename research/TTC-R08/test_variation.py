import unittest
import numpy as np
import sympy as s
from ttc_variation import *


class VariationTests(unittest.TestCase):
    def test_flat_operator(self):
        t,x,y,z=s.symbols('t x y z'); coords=(t,x,y,z); f=s.Function('f')(*coords)
        self.assertEqual(s.expand(dalembert(f,coords,s.diag(-1,1,1,1))+s.diff(f,t,2)-sum(s.diff(f,k,2) for k in (x,y,z))),0)

    def test_flrw_operator(self):
        t,x,y,z=s.symbols('t x y z'); coords=(t,x,y,z); a=s.Function('a',positive=True)(t); f=s.Function('f')(*coords)
        expected=-s.diff(f,t,2)-3*s.diff(a,t)*s.diff(f,t)/a+sum(s.diff(f,k,2) for k in (x,y,z))/a**2
        self.assertEqual(s.simplify(dalembert(f,coords,s.diag(-1,a*a,a*a,a*a),a**3)-expected),0)

    def test_spherical_flat(self):
        t,r,th,ph=s.symbols('t r theta phi',real=True); f=s.Function('f')(t,r)
        actual=dalembert(f,(t,r,th,ph),s.diag(-1,1,r*r,r*r*s.sin(th)**2),r*r*s.sin(th))
        self.assertEqual(s.simplify(actual+s.diff(f,t,2)-s.diff(f,r,2)-2*s.diff(f,r)/r),0)

    def test_rindler_operator(self):
        t,r=s.symbols('t r',positive=True); f=s.Function('f')(t,r)
        self.assertEqual(s.simplify(dalembert(f,(t,r),s.diag(-r*r,1),r)+s.diff(f,t,2)/r**2-s.diff(f,r,2)-s.diff(f,r)/r),0)

    def test_shift_operator(self):
        t,x,b=s.symbols('t x b',real=True); f=s.Function('f')(t,x); g=s.Matrix([[b*b-1,b],[b,1]])
        expected=-s.diff(f,t,2)+2*b*s.diff(f,t,x)+(1-b*b)*s.diff(f,x,2)
        self.assertEqual(s.simplify(dalembert(f,(t,x),g)-expected),0)

    def test_densitized_variation(self):
        t,x=s.symbols('t x'); a=s.Function('a',positive=True)(t); f=s.Function('f')(t,x); b=s.Symbol('b'); g=s.diag(-1,a*a)
        L=-kinetic(f,(t,x),g.inv())/2-b*f*f/2
        self.assertEqual(s.simplify(euler_density(a*L,f,(t,x))/a-dalembert(f,(t,x),g,a)+b*f),0)

    def test_polar_cartesian_residual(self):
        t,x=s.symbols('t x'); coords=(t,x); a=s.Function('a',positive=True)(t); g=s.diag(-1,a*a)
        r,p,T=[s.Function(n)(*coords) for n in ('r','p','T')]; al,be,la,v,w=s.symbols('al be la v w')
        X,Y=r*s.cos(p),r*s.sin(p); D=r*r-v*v; tau=T-w
        EX=dalembert(X,coords,g,a)-X*(al*D+2*la*tau)
        EY=dalembert(Y,coords,g,a)-Y*(al*D+2*la*tau)
        Er=dalembert(r,coords,g,a)-r*kinetic(p,coords,g.inv())-r*(al*D+2*la*tau)
        # div(r^2 grad p) = r^2 Box p + grad(r^2) dot grad p.
        Ep=r*r*dalembert(p,coords,g,a)+sum(g.inv()[i,j]*s.diff(r*r,coords[i])*s.diff(p,coords[j]) for i in range(2) for j in range(2))
        self.assertEqual(s.trigsimp(s.expand(EX*s.cos(p)+EY*s.sin(p)-Er)),0)
        self.assertEqual(s.trigsimp(s.expand(r*(-EX*s.sin(p)+EY*s.cos(p))-Ep)),0)

    def test_extended_phase_variation(self):
        t,x=s.symbols('t x'); coords=(t,x); r,p,T=[s.Function(n)(*coords) for n in ('r','p','T')]; q=s.Function('q'); K=r*r*(1+q(T)*r*r); inv=s.diag(-1,1)
        L=-kinetic(r,coords,inv)/2-K*kinetic(p,coords,inv)/2-kinetic(T,coords,inv)/2
        for f in (r,T):
            self.assertEqual(s.simplify(euler_density(L,f,coords)-dalembert(f,coords,inv)+s.diff(K,f)*kinetic(p,coords,inv)/2),0)
        self.assertEqual(s.simplify(euler_density(L,p,coords)-sum(s.diff(K*inv[i,i]*s.diff(p,coords[i]),coords[i]) for i in range(2))),0)

    def test_boundary_green_identity(self):
        x=s.Symbol('x'); u=x**3+x; eta=x*x+2*x+1
        lhs=s.integrate(-s.diff(u,x)*s.diff(eta,x),(x,0,1))
        rhs=s.integrate(s.diff(u,x,2)*eta,(x,0,1))-(eta*s.diff(u,x)).subs(x,1)+(eta*s.diff(u,x)).subs(x,0)
        self.assertEqual(lhs,rhs)

    def test_robin_boundary_variation(self):
        u,f,k,eps,eta,dn=s.symbols('u f k eps eta dn')
        B=-k*(u+eps*eta-f)**2/2
        self.assertEqual(s.simplify(-dn*eta+s.diff(B,eps).subs(eps,0)+(dn+k*(u-f))*eta),0)

    def test_second_variation(self):
        X,Y,T=s.symbols('X Y T'); params=s.symbols('a b l v w'); u=s.Matrix([X,Y,T]); eta=s.Matrix(s.symbols('e0:3')); zeta=s.Matrix(s.symbols('z0:3')); e,d=s.symbols('e d')
        U=potential(X,Y,T,*params); shifted=U.subs(dict(zip(u,u+e*eta+d*zeta)),simultaneous=True)
        self.assertEqual(s.expand(s.diff(shifted,e,d).subs({e:0,d:0})-(eta.T*s.hessian(U,list(u))*zeta)[0]),0)

    def test_covariant_stress_identity(self):
        t,x=s.symbols('t x'); coords=(t,x); a=s.Function('a',positive=True)(t); N=s.Function('N',positive=True)(x); g=s.diag(-N*N,a*a); inv=g.inv(); f=s.Function('f')(*coords); V=s.Function('V')
        L=-kinetic(f,coords,inv)/2-V(f); df=s.Matrix([s.diff(f,k) for k in coords]); stress=inv*df*df.T+s.eye(2)*L
        residual=dalembert(f,coords,g,N*a)-s.diff(V(f),f)
        self.assertEqual(s.simplify(mixed_divergence(stress,coords,g)-residual*df),s.zeros(2,1))

    def test_flrw_energy_and_charge_symbolic(self):
        t=s.Symbol('t'); X,Y,T=[s.Function(n)(t) for n in ('X','Y','T')]; a=s.Function('a',positive=True)(t); par=s.symbols('al be la v w'); U=potential(X,Y,T,*par); u=[X,Y,T]; H=s.diff(a,t)/a; p=[s.diff(f,t) for f in u]; E=[s.diff(f,t,2)+3*H*s.diff(f,t)+s.diff(U,f) for f in u]
        rho=sum(v*v for v in p)/2+U
        self.assertEqual(s.simplify(s.diff(rho,t)+3*H*sum(v*v for v in p)-sum(v*e for v,e in zip(p,E))),0)
        Q=a**3*(X*p[1]-Y*p[0])
        self.assertEqual(s.simplify(s.diff(Q,t)-a**3*(X*E[1]-Y*E[0])),0)

    def test_flrw_numerical_balance(self):
        for H in (-.1,0,.1):
            t,rho,Q,W,y=flrw_homogeneous(H)
            self.assertLess(np.max(np.abs(rho-rho[0]-W)),1e-10)
            self.assertLess(np.max(np.abs(Q-Q[0])),1e-10)
            if H>0: self.assertLess(rho[-1],rho[0])
            if H<0: self.assertGreater(rho[-1],rho[0])


if __name__=='__main__': unittest.main(verbosity=2)
