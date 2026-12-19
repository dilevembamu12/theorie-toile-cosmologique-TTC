import numpy as np

# Dimensionless ring, alpha=beta=v=1, lambda=0, T=w.
def spectrum(L,n=1,m=1):
    k=2*np.pi*n/L; q=2*np.pi*m/L; r2=1-k*k
    if r2<=0: raise ValueError('nonzero branch absent')
    return q*q+r2-np.sqrt(r2*r2+4*k*k*q*q)

def run(N=256,amp=3.,duration=8.,end=24.,cfl=.15,reverse=False):
    L=20.; dx=L/N; s=np.arange(N)*dx
    k=2*np.pi/L; kd2=4*np.sin(k*dx/2)**2/dx**2
    p=np.sqrt(1-kd2)*np.exp(1j*k*s); v=np.zeros_like(p)
    p0=p.copy(); dt=end/int(np.ceil(end/(cfl*dx))); steps=round(end/dt)
    g=np.exp(-.5*(np.minimum(s,L-s)/.7)**2)
    def h(t): return amp*np.sin(np.pi*t/duration)**2 if 0<t<duration else 0.
    def acc(p,hv): return (np.roll(p,-1)+np.roll(p,1)-2*p)/dx**2+(1-abs(p)**2-hv*g)*p
    def energy(p,v,hv): return dx*np.sum(.5*abs(v)**2+.5*abs((np.roll(p,-1)-p)/dx)**2+.25*(abs(p)**2-1)**2+.5*hv*g*abs(p)**2)
    def winding(p): return int(np.rint(np.angle(np.roll(p,-1)*p.conj()).sum()/(2*np.pi)))
    E0=energy(p,v,0); work=0.; minamp=1.; changes=[]; old=1; maxerr=0.; peak=0.
    for i in range(steps):
        t=i*dt; h0=h(t); hm=h(t+dt/2); h1=h(t+dt)
        work+=.5*dx*(hm-h0)*np.sum(g*abs(p)**2)
        v+=.5*dt*acc(p,hm); p+=dt*v; v+=.5*dt*acc(p,hm)
        work+=.5*dx*(h1-hm)*np.sum(g*abs(p)**2)
        E=energy(p,v,h1); maxerr=max(maxerr,abs(E-E0-work)); peak=max(peak,E)
        d=np.roll(p,-1)-p; a=np.clip(-np.real(p.conj()*d)/np.maximum(abs(d)**2,1e-300),0,1)
        minamp=min(minamp,float(np.min(abs(p+a*d))))
        n=winding(p)
        if n!=old: changes.append((round(t+dt,6),old,n)); old=n
    reversal_error=None
    if reverse:
        pr=p.copy(); vr=-v.copy()
        for i in range(steps-1,-1,-1):
            hm=h((i+.5)*dt)
            vr+=.5*dt*acc(pr,hm); pr+=dt*vr; vr+=.5*dt*acc(pr,hm)
        reversal_error=float(np.sqrt(dx*np.sum(abs(pr-p0)**2+abs(vr)**2)))
    return dict(reversal_error=reversal_error,N=N,amp=amp,duration=duration,end=end,dt=dt,E0=E0,Efinal=E,work=work,max_balance_error=maxerr,minamp=minamp,changes=changes,nfinal=old,peak=peak,return_error=float(np.sqrt(dx*np.sum(abs(p-p0)**2))))

if __name__=='__main__':
    for L in [8,9,9.9345882658,10,12,20]: print('spectrum',L,spectrum(L))
    for amp in [0,1,2,3,4,5,6,8]: print(run(256,amp))
    for N in [128,256,512,1024]:
        r=run(N,3,reverse=True); print('convergence',r)
        assert r['nfinal']==0 and len(r['changes'])==1 and r['max_balance_error']<2e-4 and r['reversal_error']<1e-8
    assert run(256,0)['nfinal']==1 and run(256,1)['nfinal']==1
    print('PASS: control, single phase slip, convergence and time reversal checks')
