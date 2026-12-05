"""Periodic 3D GPP, G=m=hbar=1, density=|psi|^2/(4*pi).
Poisson solves mean-subtracted source; not isolated boundary or FLRW.
"""
import numpy as np

class Box:
    def __init__(self,n=32,L=20.,eta=0.,gravity=True):
        if not isinstance(n,int) or n<8 or not np.isfinite([L,eta]).all() or L<=0: raise ValueError('invalid grid')
        self.n,self.L,self.eta,self.gravity=n,L,eta,gravity
        self.dx=L/n; self.dv=self.dx**3/(4*np.pi)
        x=(np.arange(n)-n//2)*self.dx
        self.r2=sum(a*a for a in np.meshgrid(x,x,x,indexing='ij',sparse=True))
        k=2*np.pi*np.fft.fftfreq(n,self.dx)
        self.k2=sum(a*a for a in np.meshgrid(k,k,k,indexing='ij',sparse=True))
        self.inv=np.divide(-1.,self.k2,out=np.zeros_like(self.k2),where=self.k2>0)
    def potential(self,d):
        return np.fft.ifftn(self.inv*np.fft.fftn(d)).real if self.gravity else np.zeros_like(d)
    def gaussian(self,M=2.,width=2.):
        if M<=0 or width<=0:raise ValueError('positive mass and width')
        p=np.exp(-self.r2/(2*width**2)).astype(complex)
        return p*np.sqrt(M/self.mass(p))
    def mass(self,p):return float(self.dv*np.sum(abs(p)**2))
    def diagnostics(self,p):
        d=abs(p)**2; M=self.mass(p)
        K=float(self.dv/(2*self.n**3)*np.sum(self.k2*abs(np.fft.fftn(p))**2))
        W=float(self.dv/2*np.sum(d*self.potential(d))); I=float(self.dv*self.eta/2*np.sum(d*d))
        return dict(mass=M,K=K,W=W,I=I,E=K+W+I,rms_radius=float(np.sqrt(self.dv*np.sum(self.r2*d)/M)),peak_density=float(d.max()/(4*np.pi)))
    def step(self,p,dt):
        if p.shape!=(self.n,)*3 or not np.isfinite(p).all() or not np.isfinite(dt):raise ValueError('invalid state')
        d=abs(p)**2; p=p*np.exp(-.5j*dt*(self.potential(d)+self.eta*d))
        p=np.fft.ifftn(np.exp(-.5j*dt*self.k2)*np.fft.fftn(p))
        d=abs(p)**2;return p*np.exp(-.5j*dt*(self.potential(d)+self.eta*d))
    def evolve(self,p,T,steps):
        if not isinstance(steps,int) or steps<1:raise ValueError('positive steps')
        for _ in range(steps):p=self.step(p,T/steps)
        return p

def run():
    rows=[]
    for eta in [-.2,0.,1.]:
        b=Box(32,20,eta); p=b.gaussian(); initial=b.diagnostics(p); q=b.evolve(p,2.,100); final=b.diagnostics(q)
        rows.append(dict(eta=eta,initial=initial,final=final,mass_error=abs(final['mass']/initial['mass']-1),energy_error=abs(final['E']-initial['E'])/abs(initial['E'])))
    b=Box(24,20,.2);p=b.gaussian(); q=[b.evolve(p,1.,s) for s in [10,20,40]]
    e=[float(np.linalg.norm(q[i]-q[i+1])/np.linalg.norm(q[i+1])) for i in [0,1]]
    space=[]
    for n in [24,32,48]:
        b=Box(n,20,.2);p=b.evolve(b.gaussian(),1.,50);space.append(dict(n=n,**b.diagnostics(p)))
    return dict(rows=rows,time_errors=e,time_ratio=e[0]/e[1],spatial=space,halo_formation_validated=False)
