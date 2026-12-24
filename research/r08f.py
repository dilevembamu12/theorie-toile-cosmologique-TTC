import numpy as np
def run(w, dx, k, T=200):
    x=np.arange(-40,40,dx); A=np.exp(-(x/w)**2); R=np.ones_like(A)
    dt=.15*dx**2; n=int(np.ceil(T/dt)); dt=T/n
    lap=lambda u:(np.roll(u,1)+np.roll(u,-1)-2*u)/dx**2
    out=[]
    for i in range(n):
        a2=A*A
        A,R=A+dt*(lap(A)+(-.3+.2*R+a2-a2*a2)*A),R+dt*(.5*lap(R)+.1*(1-R)-k*R*a2)
        if (i+1) in [n//2,n]:out.append((round(float(A.max()),6),round(float(np.sum(A>.5)*dx),3),round(float(R.min()),6)))
    return out
if __name__=='__main__':
    for k in [0,.05,.2,.5]:
        for w in [4,10]:print(k,w,run(w,.4,k),flush=True)
    print('refinement',run(10,.2,.2),flush=True)
    for k in [.25,.3,.35,.4]:
        for w in [4,10]:print(k,w,run(w,.4,k,400),flush=True)
