# R04A — Compression spectrale
Références v2 relues R07 2f09b0dba4857f3501e4c215d00879331fb8b333, R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Exécution conteneur attestée ce tour. R03A six minima reproduits, R04 six conditionnements contigus reproduits. R03B N=256 A=2 winding 0 à t=3.544921875, Qmax=1.3388450256740747e-14, Efinal=1.8957733278655775. R03C retour complet reproduit. Autres variantes historiques non reproduites ici.
Table : modes, RMS projection, delta E, winding retour, RMS retour.
1 .632026677 -1.079572837 0 1.135751046
3 .162458610 -.104190093 1 .273810498
5 .147798655 -.147522847 1 .182620910
9 .048439119 -.025271528 1 .086492812
17 .003653476 -.000226461 1 .003490342
33 .000132403 -2.2895227e-7 1 .000111105284
65 1.99674545e-8 -9.99200722e-15 1 2.4149751e-8
129 2.25101378e-14 0 1 2.83704302e-14
256 2.05035836e-16 0 1 3.38986030e-14
Code exécuté :
```python
import numpy as np
N=256; L=20; h=L/N; dt=h/8; steps=round(20/dt); x=np.arange(N)*h; k=2*np.pi/L; g=np.exp(-((x-10)/.7)**2/2)
z0=np.sqrt(1-(2*np.sin(k*h/2)/h)**2)*np.exp(1j*k*x); v0=np.zeros(N,complex)
def force(z,t):
 J=2*g*np.sin(np.pi*t/6)**2 if 0<=t<6 else 0
 return (np.roll(z,1)+np.roll(z,-1)-2*z)/h**2+(1-abs(z)**2-J)*z
def winding(z):return round(np.angle(np.roll(z,-1)*z.conj()).sum()/(2*np.pi))
def energy(z,v):return h*np.sum(abs(v)**2/2+abs(np.roll(z,-1)-z)**2/(2*h*h)+(abs(z)**2-1)**2/4)
def evolve(z,v,rev=False):
 z=z.copy();v=v.copy();qmax=0;events=[];n=winding(z)
 for i in range(steps):
  t=(steps-i)*dt if rev else i*dt;t1=(steps-i-1)*dt if rev else (i+1)*dt
  v+=dt/2*force(z,t);z+=dt*v;v+=dt/2*force(z,t1)
  qmax=max(qmax,abs(h*np.imag(np.vdot(z,v))))
  m=winding(z)
  if m!=n:events.append(((i+1)*dt,m));n=m
 return z,v,qmax,events
z,v,q,ev=evolve(z0,v0);print('forward',winding(z),q,ev,energy(z,v))
f=np.fft.fftfreq(N)*N
for b in [0,1,2,4,8,16,32,64,128]:
 mask=abs(f)<=b; a=np.fft.ifft(np.fft.fft(z)*mask);p=np.fft.ifft(np.fft.fft(v)*mask)
 err=np.sqrt(np.mean(abs(a-z)**2+abs(p-v)**2));de=energy(a,p)-energy(z,v)
 aa,pp,_,_=evolve(a,-p,True);print(b,mask.sum(),err,de,winding(aa),np.sqrt(np.mean(abs(aa-z0)**2+abs(pp)**2)))
```
Compression globale avec perte, nombre de variables et non bits, un état initial connu, pas d'identité arbitraire ni accès local. R04B : ensemble d'états inconnus, perturbations, capteurs et quantification. Pas de CI ni validation physique.