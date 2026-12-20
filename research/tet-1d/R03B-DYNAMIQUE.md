# R03B — Dénouement dynamique local
Référence relue R13 blob 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Réduction R03A, L=20, paramètres normalisés, lambda=0. Source externe nouvelle J=A exp(-(s-10)^2/(2*.7²)) sin²(pi*t/6) pour 0<=t<6, zéro ensuite. Equation z_tt=z_ss+(1-|z|²)z-Jz. Potentiel additionnel J|z|²/2. Travail W= intégrale J_t |z|²/2. Source O(2) invariante, charge Noether conservée analytiquement. Pas de mesure numérique de charge ici.
Benchmark réellement exécuté localement, Verlet, dt=h/8, état stationnaire discret exact r²=1-(2sin(kh/2)/h)². A=0,1,2,4,8,12 à N=256 : nombres de transitions 0,0,1,5,5,5 ; états finaux 1,1,0,0,0,0. A=2 convergence N=128,256,512,1024 : premier changement winding à 3.55469,3.54492,3.54492,3.54248 ; résidus Efin-E0-W -4.4651e-5,-1.0084e-5,-2.7770e-6,-6.2952e-7. N=1024 E0=.93825310366 Efin=1.89582774983 W=.95757527569 min amplitude .00021324495. Winding polygonal observé, zéro continu non certifié ; convergence spatiale/temporelle conjointe seulement. Pas de stabilité asymptotique, pas de restitution d'état inconnu. A=2 meilleur parmi essais pour transition unique, pas seuil optimal.
Code reproductible:
```python
import numpy as np
def run(N,A,L=20):
 h=L/N; dt=h/8; x=np.arange(N)*h; k=2*np.pi/L; kd=2*np.sin(k*h/2)/h
 z=np.sqrt(1-kd**2)*np.exp(1j*k*x); v=np.zeros(N,complex); g=np.exp(-((x-L/2)/.7)**2/2)
 def force(z,t):
  J=A*g*np.sin(np.pi*t/6)**2 if t<6 else 0
  return (np.roll(z,1)+np.roll(z,-1)-2*z)/h**2+(1-abs(z)**2-J)*z
 def energy(z,v): return h*np.sum(abs(v)**2/2+abs(np.roll(z,-1)-z)**2/(2*h*h)+(abs(z)**2-1)**2/4)
 def power(z,t): return h*np.sum(g*abs(z)**2)*A*np.pi/12*np.sin(np.pi*t/3) if t<6 else 0
 E0=energy(z,v); W=0; old=power(z,0); mn=1; events=[]; n=1
 for i in range(round(20/dt)):
  t=i*dt; v+=dt/2*force(z,t); z+=dt*v; v+=dt/2*force(z,t+dt); new=power(z,t+dt); W+=dt*(old+new)/2; old=new
  m=round(np.angle(np.roll(z,-1)*z.conj()).sum()/(2*np.pi)); mn=min(mn,min(abs(z)))
  if m!=n: events.append((round(t+dt,5),m)); n=m
 return E0,energy(z,v),W,energy(z,v)-E0-W,mn,events
for A in [0,1,2,4,8,12]: print(256,A,run(256,A))
for N in [128,512,1024]: print(N,2,run(N,2))
```
Suite R03C : inversion temporelle complète, robustesse et information, bilan de charge, localisation du zéro. Pas de CI ni validation physique. Aucun changement v2/master.