# R05B — Récepteur conservatif
R07/R13 v2 relus intégralement : 2f09b0dba4857f3501e4c215d00879331fb8b333 et 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Extension externe du mode radial linéarisé m²=2. Hamiltonien positif E=h sum(p²/2+gradient²/2+u²)+(r²+4q²+g(u_j-q)²)/2, g=.5. Oscillateur local, pas de dissipation. Fraction stockée exclut énergie du ressort de couplage. Unités normalisées. Paquet gaussien quasi incident (non compact, pas exactement unidirectionnel), centre B-10, distance fixe. Durée 2L. 12 simulations et 12 inversions globales effectivement exécutées.
L,h,type,peak,tpeak,end,max sampled relative energy error,reverse RMS
40,.2,uniform,.0061067196,4.36,.0009995743,.0001996123,1.72248e-14
40,.2,packet,.1616345385,77.08,.1419646162,.0000572277,5.2618e-15
40,.1,uniform,.0061123837,4.36,.0010716934,.0000501676,4.14805e-14
40,.1,packet,.1594145386,75.57,.1368203316,.0000161655,1.32147e-14
80,.2,uniform,.0030628718,4.36,.0004791014,.0001996922,2.71916e-14
80,.2,packet,.1572826786,20.7,.001199989,.0000541757,5.067e-15
80,.1,uniform,.0030657127,4.36,.0006022699,.0000500748,6.11777e-14
80,.1,packet,.1553533769,20.66,.0022933752,.0000132639,1.36664e-14
160,.2,uniform,.001533825,4.36,.0000808865,.0001997323,3.23922e-14
160,.2,packet,.1572826786,20.7,.0358055013,.0000479993,5.65135e-15
160,.1,uniform,.0015352477,4.36,.0001143427,.0000500282,8.06821e-14
160,.1,packet,.1553533769,20.66,.0297690702,.0000119068,1.40305e-14
Code exécuté :
```python
import numpy as np
for L in [40,80,160]:
 for h in [.2,.1]:
  N=round(L/h); x=np.arange(N)*h; dt=h/10; g=.5; om=2.; j=N//2
  for kind in ['uniform','packet']:
   if kind=='uniform': u=np.ones(N);p=np.zeros(N)
   else:
    d=x-(L/2-10);u=np.exp(-d*d/8)*np.cos(np.sqrt(2)*d);p=np.exp(-d*d/8)*(2*np.sin(np.sqrt(2)*d)+.70710678*d/4*np.cos(np.sqrt(2)*d))
   q=r=0.
   def force(u,q):
    a=(np.roll(u,1)+np.roll(u,-1)-2*u)/h**2-2*u;a[j]-=g*(u[j]-q)/h
    return a,-om**2*q+g*(u[j]-q)
   def energy(u,p,q,r):return h*np.sum(p*p/2+(np.roll(u,-1)-u)**2/(2*h*h)+u*u)+(r*r+om**2*q*q+g*(u[j]-q)**2)/2
   E=energy(u,p,q,r); peak=0.;tp=0.;err=0.;initial=(u.copy(),p.copy());steps=round(2*L/dt)
   for i in range(steps):
    a,b=force(u,q);p+=dt/2*a;r+=dt/2*b;u+=dt*p;q+=dt*r;a,b=force(u,q);p+=dt/2*a;r+=dt/2*b
    f=(r*r+om**2*q*q)/2/E
    if f>peak:peak=f;tp=(i+1)*dt
    if i%100==0:err=max(err,abs(energy(u,p,q,r)/E-1))
   end=f;p=-p;r=-r
   for i in range(steps):
    a,b=force(u,q);p+=dt/2*a;r+=dt/2*b;u+=dt*p;q+=dt*r;a,b=force(u,q);p+=dt/2*a;r+=dt/2*b
   rev=np.sqrt(np.mean((u-initial[0])**2+(p+initial[1])**2)+q*q+r*r)
   print(L,h,kind,peak,tp,end,err,rev)
```
Réversibilité globale seulement, pas restitution par oscillateur seul. Maximum tardif L40 affecté par recirculation. Deux variables q,r ne peuvent encoder arbitrairement 2N variables. R05C : couplage commutable, travail externe, banque de résonateurs, restitution locale et fidélité. Pas de CI ni validation physique.