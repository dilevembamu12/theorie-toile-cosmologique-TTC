# R05C — Verrou résonant
R07/R13 v2 relus intégralement, blobs 2f09b0dba4857f3501e4c215d00879331fb8b333 et 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Reprendre R05B paquet L80, h=.2,.1, mêmes conditions initiales. Couplage g=.5 jusqu'à t20, rampe cosinus vers zéro entre 20 et 21, isolation jusqu'à 41, rampe inverse jusqu'à 42, puis .5. Travail W=integrale g'(u_j-q)^2/2. Deux simulations réellement exécutées. Fraction oscillateur E_q/E_initial aux temps 20,21,31,41,42,50,70 :
h=.2 : .148047188,.154564617,.154610441,.154555227,.145542927,.119284905,.051210200
h=.1 : .146586866,.152957830,.152968465,.152954624,.144700575,.118748797,.051232941
W/E initial à 21 : -.001697296,-.001515463 ; à 42 : .006062682,.006555937 respectivement. Résidu relatif max 3.7428851e-5,9.2277782e-6.
Code de remplacement de la boucle R05B (g initial .5, force et energy prennent g en argument) :
```python
def g(t):return .5 if t<20 else .25*(1+np.cos(np.pi*(t-20))) if t<21 else 0 if t<41 else .25*(1-np.cos(np.pi*(t-41))) if t<42 else .5
E=energy(u,p,q,r,g(0)); W=0; err=0
for i in range(round(70/dt)):
 t=i*dt; a,b=force(u,q,g(t));p+=dt/2*a;r+=dt/2*b
 old=(u[j]-q)**2;u+=dt*p;q+=dt*r;new=(u[j]-q)**2
 W+=(g(t+dt)-g(t))*(old+new)/4
 a,b=force(u,q,g(t+dt));p+=dt/2*a;r+=dt/2*b
 err=max(err,abs(energy(u,p,q,r,g(t+dt))-E-W)/E)
 if i+1 in [round(t0/dt) for t0 in [20,21,31,41,42,50,70]]:print(h,round((i+1)*dt,2),(r*r+4*q*q)/2/E,W/E,err)
```
Isolation conserve exactement E_q en continu ; oscillations numériques de Verlet. Réouverture réduit E_q mais ne prouve pas restitution fidèle du paquet, champ résiduel présent et travail externe non nul. Pas de banque multimode ni CI ni validation physique. R05D : restitution dans canal vide, fidélité, banque multimode et rang de capture.