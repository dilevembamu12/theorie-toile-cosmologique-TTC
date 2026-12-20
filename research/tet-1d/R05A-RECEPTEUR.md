# R05A — Récepteur local dissipatif
R07 et R13 v2 relus intégralement, blobs 2f09b0dba4857f3501e4c215d00879331fb8b333 et 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c.
Mode radial linéarisé m²=2, unités normalisées, amortissement local externe gamma. u_tt=u_ss-2u-gamma*u_t. E=integrale (p²+u_s²+2u²)/2 ; dE/dt=-integrale gamma*p². Absorption comptabilisée, pas de stockage réversible ni identité. Initial u=1 normalisé (amplitude physique arbitrairement petite pour linéarisation), p=0, anneau. Durée 2L, largeur récepteur 4. Exécution conteneur réelle :
L,h,fraction absorbée,temps 50%,résidu relatif
40,.2,.17924716778621658,None,-5.619556880258614e-05
40,.1,.17934804383266967,None,-1.4008847383806255e-05
80,.2,.09705554144630861,None,-3.815160527729233e-05
80,.1,.09711189984046713,None,-9.44961217612672e-06
160,.2,.053179444139266174,None,-3.078959194340314e-05
160,.1,.05321315132467641,None,-7.465748004698014e-06
Code exécuté :
```python
import numpy as np
for L in [40,80,160]:
 for h in [.2,.1]:
  N=round(L/h); x=np.arange(N)*h; dt=h/10; d=np.minimum(x,L-x); g=np.where(d<2,np.cos(np.pi*d/4)**2,0); m2=2.; u=np.ones(N); p=np.zeros(N); E0=L; absorbed=0.; t50=None
  def force(u):return (np.roll(u,1)+np.roll(u,-1)-2*u)/h**2-m2*u
  for i in range(round(2*L/dt)):
   old=p.copy(); p*=np.exp(-g*dt/2); absorbed+=h*np.sum(old**2-p**2)/2
   p+=dt/2*force(u);u+=dt*p;p+=dt/2*force(u)
   old=p.copy();p*=np.exp(-g*dt/2);absorbed+=h*np.sum(old**2-p**2)/2
   if t50 is None and absorbed>=E0/2:t50=(i+1)*dt
  E=h*np.sum(p*p/2+(np.roll(u,-1)-u)**2/(2*h*h)+m2*u*u/2)
  print(L,h,absorbed/E0,t50,(E+absorbed-E0)/E0)
```
Limites : durée finie, énergie initiale proportionnelle à L, pas de mesure de flux distant ni preuve de loi asymptotique. Mode massif uniforme initial à vitesse de groupe nulle dans le modèle libre. Amortissement crée des perturbations locales, ne constitue pas une force attractive. R05B : récepteur oscillateur couplé conservatif, comparer paquet incident et fond uniforme, énergie stockée et restitution. Pas de CI ni validation physique.