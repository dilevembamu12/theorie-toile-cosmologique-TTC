from fractions import Fraction
import sympy as s
G,T,P,a,b,l,v,w,K,C,r,M,N,xi=s.symbols('Gamma T Phi alpha beta lambda v_Gamma v_T K C r M G xi')
D=dict(zip((G,T,P,a,b,l,v,w,K,C,r,M,N,xi),(1,1,0,0,2,1,1,1,2,1,-1,1,-2,0)))
def dim(e):
    e=s.sympify(e)
    if e.is_number:return 0
    if e.is_Symbol:return D[e]
    if e.is_Add:
        ds={dim(x) for x in e.args}
        if len(ds)!=1:raise ValueError(f'Inhomogeneous: {e}: {ds}')
        return ds.pop()
    if e.is_Mul:return sum(map(dim,e.args))
    if e.is_Pow:
        if not e.exp.is_Rational:raise ValueError('Nonconstant exponent')
        return dim(e.base)*e.exp
    if e.func==s.exp:
        if dim(e.args[0])!=0:raise ValueError('Dimensionful exponential')
        return 0
    raise ValueError(f'Unsupported: {e}')
U=a*(G**2-v**2)**2/4+b*(T-w)**2/2+l*T*G**2
UR=a*(G**2-v**2)**2/4+b*(T-w)**2/2+l*(T-w)*(G**2-v**2)
if __name__=='__main__':
    for name,e in [('U',U),('UR',UR),('dU/dGamma',s.diff(U,G)),('dU/dT',s.diff(U,T)),('K',G**2*s.exp(xi*(T-w)/M)),('v_flat squared',2*s.pi*N*C**2/(v**2*r**2))]:
        print(name,dim(e))
