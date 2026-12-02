"""TTC-R02 field-space geometry, in dimensionless test coordinates."""
import math
import sympy as s

r = s.Symbol('r', positive=True)
t, x, y, b, z = s.symbols('t x y b z', real=True)
k = s.Symbol('k', nonnegative=True)
q = k*s.exp(z*t)
f0 = r
f_bad = r*s.exp(b*t)
f_good = r*s.sqrt(1+q*r**2)


def invariants(f):
    """Warped metric dr^2+dt^2+f^2 dphi^2, base flat, r>0."""
    h = s.hessian(f, (r, t)).applyfunc(lambda a: s.simplify(a/f))
    scalar = s.simplify(-2*s.trace(h))
    kretschmann = s.simplify(4*s.trace(h*h))
    return h, scalar, kretschmann


def cartesian_metric(q_value=q):
    """Smooth candidate with K=r^2(1+q(T)r^2). Coordinates X,Y,T."""
    a = s.Matrix([-y, x, 0])
    return s.eye(3)+q_value*a*a.T


def winding(samples):
    """Winding of a closed nonzero complex polygon, not arbitrary weighted edges.

    Each edge must avoid the origin; sufficiently dense sampling is needed to
    infer winding of a continuous underlying path. Closure is implicit.
    """
    if len(samples) < 3 or any(abs(v) <= 1e-12 for v in samples):
        raise ValueError('Need at least three nonzero samples')
    total = 0.0
    for a, c in zip(samples, samples[1:]+samples[:1]):
        d = c/a
        if d.real <= 0 and abs(d.imag) <= 1e-12*abs(d):
            raise ValueError('Edge crosses origin or is numerically ambiguous')
        total += math.atan2(d.imag, d.real)
    n = round(total/(2*math.pi))
    if abs(total-2*math.pi*n) > 1e-8:
        raise ValueError('Unresolved winding')
    return n
