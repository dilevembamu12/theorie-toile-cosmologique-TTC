import numpy as np
from math import sqrt
I=np.eye(2); X=np.array([[0,1],[1,0]]); Z=np.diag([1,-1]); H=np.array([[1,1],[1,-1]])/sqrt(2)
def reduced(r): return np.trace(r.reshape(2,2,2,2),axis1=0,axis2=2)
def dist(a,b): return sum(abs(np.linalg.eigvalsh(a-b)))/2
for p in [0,.1,.5,.9,1]:
    psi=np.array([sqrt(p),0,0,sqrt(1-p)]); r=np.outer(psi,psi); b=reduced(r)
    for u in [I,X,Z,H]:
        k=np.kron(u,I); assert dist(b,reduced(k@r@k.T))<1e-12
    for q in [0,.2,1]:
        ks=[np.diag([1,sqrt(1-q)]),np.array([[0,sqrt(q)],[0,0]])]
        out=sum(np.kron(k,I)@r@np.kron(k,I).T for k in ks)
        assert dist(b,reduced(out))<1e-12
print('PASS: 35 local channel cases; trace distance < 1e-12')
for L in [10,100,1000,10000]:
    print(L, L, 2, L/2)
