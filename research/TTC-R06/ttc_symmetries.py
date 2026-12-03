"""TTC-R06: classical Noether identities and separate gauge extension."""
import numpy as np
import sympy as s


def metric(n):
    return s.diag(-1, *([1]*(n-1)))


def grad(f, coords):
    return s.Matrix([s.diff(f, x) for x in coords])


def div(j, coords):
    return sum(s.diff(j[i], x) for i,x in enumerate(coords))


def box(f, coords):
    return div(metric(len(coords))*grad(f, coords), coords)


def euler(L, f, coords):
    """Euler derivative δS/δf in flat coordinates."""
    return s.diff(L, f)-sum(s.diff(s.diff(L,s.diff(f,x)),x) for x in coords)


def scalar_model(coords):
    X,Y,T=[s.Function(n)(*coords) for n in ('X','Y','T')]
    a,b,l,v,w=s.symbols('alpha beta lambda v w', real=True)
    D=X*X+Y*Y-v*v; tau=T-w
    U=a*D**2/4+b*tau**2/2+l*tau*D
    u=(X,Y,T); eta=metric(len(coords)); ds=[grad(f,coords) for f in u]
    L=-sum((d.T*eta*d)[0] for d in ds)/2-U
    E=s.Matrix([box(f,coords)-s.diff(U,f) for f in u])
    j=eta*(Y*ds[0]-X*ds[1])
    stress=sum((eta*d*d.T*eta for d in ds),s.zeros(len(coords)))+eta*L
    return u,U,L,E,j,stress


def gauge_model(coords):
    r,phi,T=[s.Function(n)(*coords) for n in ('r','phi','T')]
    A=s.Matrix([s.Function('A'+str(i))(*coords) for i in range(len(coords))])
    g=s.Symbol('g', real=True, nonzero=True)
    eta=metric(len(coords)); C=grad(phi,coords)-g*A
    F=s.Matrix(len(coords),len(coords),lambda i,j:s.diff(A[j],coords[i])-s.diff(A[i],coords[j]))
    raised=eta*F*eta
    L=-(r*r*(C.T*eta*C)[0])/2-sum(F[i,j]*raised[i,j] for i in range(len(coords)) for j in range(len(coords)))/4
    # Remaining scalar terms are independent of phi and A.
    j=-r*r*eta*C
    Ephi=-div(j,coords)
    EA=s.Matrix([sum(s.diff(raised[i,jj],coords[i]) for i in range(len(coords)))-g*j[jj] for jj in range(len(coords))])
    return r,phi,A,g,C,F,L,j,Ephi,EA


def link_energy(psi, edges):
    """Illustrative U(1)-covariant graph energy; not a semantic model.
    Each oriented tuple (i,j,w,theta) represents one undirected edge,
    with theta changing sign if orientation is reversed.
    """
    return sum(w*abs(psi[i]-np.exp(1j*theta)*psi[j])**2/2 for i,j,w,theta in edges)


def transform_links(psi, edges, chi):
    return psi*np.exp(1j*chi), [(i,j,w,theta+chi[i]-chi[j]) for i,j,w,theta in edges]
