import numpy as np

# Dimensionless periodic ring, alpha=beta=v=1, w=0, |lam|<1/sqrt(2).
def spectrum(L,lam,n=1):
    k=2*np.pi*n/L; A=1-2*lam**2; r2=1-k*k/A
    if r2<=0: return None
    q=2*np.pi/L*np.arange(1,65)
    vals=[]
    for x in q:
        H=np.array([[x*x+2*r2,2j*k*x,2*lam*np.sqrt(r2)],[-2j*k*x,x*x,0],[2*lam*np.sqrt(r2),0,x*x+1]],complex)
        vals.append(np.linalg.eigvalsh(H)[0])
    return min(vals)

def run(N=256,lam=.3,amp=3.,n=1,noise=0.,reverse_noise=None,seed=2026):
    L=20.; dx=L/N; s=np.arange(N)*dx; k=2*np.pi*n/L
    A=1-2*lam**2; kd2=4*np.sin(k*dx/2)**2/dx**2
    p=np.sqrt(1-kd2/A)*np.exp(1j*k*s); T=np.full(N,lam*kd2/A)
    v=np.zeros_like(p); z=np.zeros_like(T); rng=np.random.default_rng(seed)
    def perturb(a,b,eps):
        # Smooth reproducible perturbation with combined L2 norm eps.
        f=sum(rng.normal()*np.cos(2*np.pi*m*s/L)+rng.normal()*np.sin(2*np.pi*m*s/L) for m in range(1,5))
        g=sum(rng.normal()*np.cos(2*np.pi*m*s/L)+rng.normal()*np.sin(2*np.pi*m*s/L) for m in range(1,5))
        j=sum(rng.normal()*np.cos(2*np.pi*m*s/L)+rng.normal()*np.sin(2*np.pi*m*s/L) for m in range(1,5))
        scale=eps/np.sqrt(dx*np.sum(f*f+g*g+j*j)); a+=scale*(f+1j*g); b+=scale*j
    if noise: perturb(p,T,noise)
    p0=p.copy(); T0=T.copy(); end=24.; dur=8.; steps=int(np.ceil(end/(.15*dx))); dt=end/steps
    d=np.minimum(s,L-s); g=np.where(d<1.8,np.cos(np.pi*d/3.6)**2,0.)
    def h(t): return amp*np.sin(np.pi*t/dur)**2 if 0<t<dur else 0.
    def lap(a): return (np.roll(a,1)+np.roll(a,-1)-2*a)/dx**2
    def acc(p,T,hv):
        D=abs(p)**2-1
        return lap(p)-(D+2*lam*T+hv*g)*p,lap(T)-T-lam*D
    def E(p,T,v,z,hv):
        D=abs(p)**2-1
        return dx*np.sum(.5*(abs(v)**2+z*z)+.5*(abs((np.roll(p,-1)-p)/dx)**2+((np.roll(T,-1)-T)/dx)**2)+.25*D*D+.5*T*T+lam*T*D+.5*hv*g*abs(p)**2)
    def winding(p): return int(np.rint(np.angle(np.roll(p,-1)*p.conj()).sum()/(2*np.pi)))
    def step(p,T,v,z,hv):
        a,b=acc(p,T,hv); v+=.5*dt*a; z+=.5*dt*b; p+=dt*v; T+=dt*z
        a,b=acc(p,T,hv); v+=.5*dt*a; z+=.5*dt*b
    E0=E(p,T,v,z,0); work=0.; err=0.; qerr=0.; old=winding(p); changes=[]; peakT=0.
    for i in range(steps):
        t=i*dt; h0,hm,h1=h(t),h(t+dt/2),h(t+dt)
        work+=.5*dx*(hm-h0)*np.sum(g*abs(p)**2)
        step(p,T,v,z,hm)
        work+=.5*dx*(h1-hm)*np.sum(g*abs(p)**2)
        ef=E(p,T,v,z,h1); err=max(err,abs(ef-E0-work)); qerr=max(qerr,abs(dx*np.sum(np.imag(p.conj()*v))))
        peakT=max(peakT,np.max(abs(T)))
        m=winding(p)
        if m!=old: changes.append((round(t+dt,6),old,m)); old=m
    rev=None; rev_n=None
    if reverse_noise is not None:
        pr=p.copy(); Tr=T.copy(); vr=-v.copy(); zr=-z.copy()
        if reverse_noise: perturb(vr,zr,reverse_noise)
        for i in range(steps-1,-1,-1): step(pr,Tr,vr,zr,h((i+.5)*dt))
        rev=float(np.sqrt(dx*np.sum(abs(pr-p0)**2+(Tr-T0)**2+abs(vr)**2+zr*zr))); rev_n=winding(pr)
    return dict(N=N,lam=lam,amp=amp,n=n,noise=noise,reverse_noise=reverse_noise,changes=changes,nfinal=old,E0=E0,Efinal=ef,work=work,balance=err,Qerr=qerr,peakT=peakT,reverse_error=rev,reverse_n=rev_n), (p,T,v,z)

if __name__=='__main__':
    for lam in [0,.3,.5,.65]:
        print('spectrum',lam,spectrum(20,lam))
        for H in [0,1,2,3,4]: print('scan',run(lam=lam,amp=H)[0])
    for N in [128,256,512,1024]: print('convergence',run(N=N,reverse_noise=0)[0])
    for eps in [1e-6,1e-4,1e-2,.1]: print('robustness',run(noise=eps,reverse_noise=eps)[0])
    a,pa=run(n=1); b,pb=run(n=-1)
    print('opposite winding',a['nfinal'],b['nfinal'],'L2 field distance',np.sqrt(20/256*np.sum(abs(pa[0]-pb[0])**2)),'conjugacy error',np.max(abs(pa[0]-pb[0].conj())))
