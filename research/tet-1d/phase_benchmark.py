"""R01 local phase benchmark, exact right-moving compact pulse on a ring.
Dimensionless units c=1, stiffness K=1. Not a simulation of real matter.
"""
import math

def f(z):
    return (1-z*z)**3 if abs(z)<1 else 0.0

def df(z):
    return -6*z*(1-z*z)**2 if abs(z)<1 else 0.0

def wrap(s,L):
    return (s+L/2)%L-L/2

def phase(s,t,L,b):
    return b*f(wrap(s-t,L))

def energy(t,L,dx=0.025):
    n=round(L/dx)
    h=L/n
    return h*sum(df(wrap((j+0.5)*h-t,L))**2 for j in range(n))

def main():
    print('L, detector, front_time, pre_signal_max, center_contrast, energy, relative_drift')
    for L in (20,40,80):
        B=L/2
        front=B-1
        pre=max(abs(phase(B,i/20,L,1)-phase(B,i/20,L,-1)) for i in range(round(20*front)+1))
        contrast=abs(phase(B,B,L,1)-phase(B,B,L,-1))
        e0=energy(0,L)
        drift=max(abs(energy(t,L)-e0)/e0 for t in (0.013, B/2+0.019, B+0.007))
        print(f'{L},{B:g},{front:g},{pre:.3g},{contrast:.3g},{e0:.9f},{drift:.3g}')
        assert pre==0 and contrast==2 and drift<1e-5
    print('PASS: local support and numerical energy quadrature checks')
if __name__=='__main__':
    main()
