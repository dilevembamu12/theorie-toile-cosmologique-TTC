"""TTC-R04: classical tree-level spectrum at homogeneous stationary fields.
Numerical inputs are expressed in a fixed common energy unit.
"""
import math
import numpy as np


def broken_hessian(alpha, beta, coupling, p):
    if p <= 0 or not all(map(math.isfinite, (alpha, beta, coupling, p))):
        raise ValueError('finite parameters and p > 0 required')
    return np.array([[2*alpha*p*p, 0, 2*coupling*p],
                     [0, 0, 0], [2*coupling*p, 0, beta]], dtype=float)


def broken_modes(alpha, beta, coupling, p, q=0.0, phase=0.0):
    """Return (m_minus^2, 0, m_plus^2), G-orthonormal columns, H, G.
    Order identifies branches, not sorted across the Goldstone mode.
    A negative eigenvalue is not a real particle mass. q >= 0 is R02 extension.
    """
    H0 = broken_hessian(alpha, beta, coupling, p)
    if q < 0 or not math.isfinite(q) or not math.isfinite(phase):
        raise ValueError('finite q >= 0 and phase required')
    a, b, c = H0[0,0], H0[2,2], H0[0,2]
    gap = math.hypot(a-b, 2*c)
    theta = 0.5*math.atan2(2*c, a-b) if gap else 0.0
    ct, st = math.cos(theta), math.sin(theta)
    low, high = (a+b-gap)/2, (a+b+gap)/2
    # Recover the smaller-magnitude root by the product to reduce cancellation.
    # Parameter cancellation in the determinant remains possible near criticality.
    det = 2*p*p*math.fsum((alpha*beta, -2*coupling*coupling))
    if abs(high) >= abs(low) and high != 0:
        low = det/high
    elif low != 0:
        high = det/low
    norm = math.sqrt(1+q*p*p)
    V0 = np.array([[-st, 0, ct], [0, 1/norm, 0], [ct, 0, st]])
    G0 = np.diag([1, norm*norm, 1])
    cp, sp = math.cos(phase), math.sin(phase)
    R = np.array([[cp,-sp,0], [sp,cp,0], [0,0,1]])
    return np.array([low,0,high]), R@V0, R@H0@R.T, R@G0@R.T


def symmetric_masses(B, beta):
    """At X=Y=0 with beta != 0 and T=T_star(0)."""
    return np.array([-B,-B,beta], dtype=float)


def omega_squared(k, mass_squared):
    if k < 0:
        raise ValueError('k is the magnitude of spatial momentum')
    return k*k+mass_squared


def effective_kernel(z, a, b, c):
    """Euclidean quadratic kernel after eliminating T at tree level; z=k_E^2."""
    if b <= 0 or z < 0:
        raise ValueError('b > 0 and z >= 0 required')
    return z+a-c*c/(z+b)
