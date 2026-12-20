# R04B — Identités multiples
Références v2 relues R07 2f09b0dba4857f3501e4c215d00879331fb8b333 et R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Exécution réelle conteneur. Douze états proches, phases aléatoires seed 42, tous winding initial 1, final aller 0. Distance minimale initiale RMS .014306729289367692. Classification par plus proche voisin dans l'espace champ/vitesse, catalogue de référence connu seulement pour évaluation.
Modes | RMS moyen | RMS max | winding restauré /12 | identité classée /12
1 1.149454879 1.164677154 0 2
3 .450439430 .716483739 12 1
5 .269503878 .367109288 12 3
9 .090944299 .146037318 12 12
17 .005216238 .008431548 12 12
33 .000118990 .000144262 12 12
65 2.5677857e-8 4.0250115e-8 12 12
256 3.7944921e-14 4.104938e-14 12 12
33 modes satisfait marge suffisante erreur max < demi séparation minimale .00715336 ; 17 ne satisfait pas cette borne uniforme malgré classification correcte. 9 modes classification correcte ne signifie pas reconstruction fidèle. 3 modes restaurent winding mais échouent identité.
Code exécuté :
```python
import numpy as np
N=256; L=20; h=L/N; dt=h/8; steps=round(20/dt); x=np.arange(N)*h; k=2*np.pi/L; g=np.exp(-((x-10)/.7)**2/2); f=np.fft.fftfreq(N)*N
rng=np.random.default_rng(42); B=12
base=np.sqrt(1-(2*np.sin(k*h/2)/h)**2)*np.exp(1j*k*x)
z0=np.array([base*(1+.03*np.cos(2*k*x+a))*np.exp(1j*.05*np.sin(3*k*x+b)) for a,b in rng.uniform(0,2*np.pi,(B,2))]); v0=np.zeros_like(z0)
def force(z,t):
 J=2*g*np.sin(np.pi*t/6)**2 if 0<=t<6 else 0
 return (np.roll(z,1,axis=-1)+np.roll(z,-1,axis=-1)-2*z)/h**2+(1-abs(z)**2-J)*z
def evolve(z,v,rev=False):
 z=z.copy();v=v.copy()
 for i in range(steps):
  t=(steps-i)*dt if rev else i*dt;t1=(steps-i-1)*dt if rev else (i+1)*dt
  v+=dt/2*force(z,t);z+=dt*v;v+=dt/2*force(z,t1)
 return z,v
def winding(z):return np.rint(np.angle(np.roll(z,-1,axis=-1)*z.conj()).sum(axis=-1)/(2*np.pi)).astype(int)
z,v=evolve(z0,v0); print('forward',winding(z)); print('min separation',np.min(np.where(np.eye(B),np.inf,np.sqrt(np.mean(abs(z0[:,None]-z0[None,:])**2,axis=-1)))))
for b in [0,1,2,4,8,16,32,128]:
 mask=abs(f)<=b;a=np.fft.ifft(np.fft.fft(z)*mask);p=np.fft.ifft(np.fft.fft(v)*mask);aa,pp=evolve(a,-p,True)
 dist=np.sqrt(np.mean(abs(aa[:,None]-z0[None,:])**2+abs(pp[:,None])**2,axis=-1)); err=dist.diagonal();print(mask.sum(),np.mean(err),np.max(err),sum(winding(aa)==1),sum(dist.argmin(axis=1)==np.arange(B)))
```
Limites : famille étroite à deux paramètres, accès global, pas de quantification ni bruit ni capteurs, pas de validation physique ni CI. R04C : capteurs distribués, aliasing, quantification et bruit.