# R05D — Restitution dans un canal vierge
R07/R13 v2 relus intégralement, blobs 2f09b0dba4857f3501e4c215d00879331fb8b333 et 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Modèle radial linéaire, deux anneaux L80 h=.2 dt=.02, quatre paquets orthonormalisés dans la métrique énergétique. Banque M=1,2,4,8 au même site, fréquences 1.6 à 3 (M1=2), couplage total .5 réparti, rampe symétrique 1 unité, durée 21. Copie numérique des coordonnées mémoire et inversion des vitesses vers canal vierge : transfert physique de mémoire non modélisé. 16 captures et 16 restitutions exécutées en batch. Fractions E/E0, fidélité cosinus énergétique carré vers état initial à vitesses inversées. Résultats par quatre entrées :
M1 capture .09224253 .09290965 .01430578 .0129 ; sortie .04983687 .0512673 .0076767 .00712267 ; F .16695705 .16479002 .0307677 .03244459 ; singular values .32660028 .32510032
M2 capture .03659861 .03231319 .00597659 .00540675 ; sortie .01188924 .01099188 .00117551 .00107196 ; F .11574128 .12622661 .02992268 .03286373 ; singular values .19930474 .18538315 .05597335 .05543318
M4 capture .01616213 .01549156 .00983086 .00970925 ; sortie .00133085 .00129596 .0002848 .00027891 ; F .19134139 .19875058 .3398966 .34792674 ; singular values .12775434 .12427309 .09899622 .09812529
M8 capture .00901986 .00883479 .00563125 .00558224 ; sortie .000228929558 .000225230944 .0000734885491 .0000730096263 ; F .34212918 .35072663 .43033275 .43340143 ; singular values .09581083 .09354041 .0749237 .07433074.
Max absolute energy residual 7.0193e-6 (E0=.5). Work net fractions by M: M1 [-.0000739315,.005160344,-.002574755,-.004351599], M2 [-.00478291,-.0162215,-.00071632,-.0019828], M4 [-.00409351,-.01147543,-.00101779,-.00138551], M8 [-.00400362,-.01135586,-.00096018,-.00139927].
Reproduction: 
```python
import numpy as np
L=80; h=.2; N=round(L/h); dt=h/10; x=np.arange(N)*h; j=N//2
D=x-(L/2-10); env=np.exp(-D*D/8)
U=np.array([env*np.cos(k*D+ph) for k in [1.,2.] for ph in [0,np.pi/2]])
P=np.array([env*(np.sqrt(k*k+2)*np.sin(k*D+ph)+k/np.sqrt(k*k+2)*D/4*np.cos(k*D+ph)) for k in [1.,2.] for ph in [0,np.pi/2]])
def inner(u,p,v,r):return h*(u@v.T*2+p@r.T+(np.roll(u,-1,axis=1)-u)@(np.roll(v,-1,axis=1)-v).T/h**2)
G=inner(U,P,U,P); C=np.linalg.inv(np.linalg.cholesky(G)); U=C@U; P=C@P
for M in [1,2,4,8]:
 om=np.linspace(1.6,3,M) if M>1 else np.array([2.]); g=.5/M
 def run(u,p,q,r):
  W=np.zeros(4); E0=np.diag(inner(u,p,u,p))/2+np.sum(r*r+om**2*q*q,axis=1)/2
  def coupling(t):return g*np.sin(np.pi*min(t,1)/2)**2*np.sin(np.pi*min(21-t,1)/2)**2
  def force(u,q,a):
   d=u[:,j,None]-q; f=(np.roll(u,1,axis=1)+np.roll(u,-1,axis=1)-2*u)/h**2-2*u; f[:,j]-=a*d.sum(axis=1)/h;return f,-om**2*q+a*d
  for i in range(round(21/dt)):
   a=coupling(i*dt); b=coupling((i+1)*dt); f,z=force(u,q,a);p+=dt/2*f;r+=dt/2*z;old=np.sum((u[:,j,None]-q)**2,axis=1);u+=dt*p;q+=dt*r;new=np.sum((u[:,j,None]-q)**2,axis=1);W+=(b-a)*(old+new)/4;f,z=force(u,q,b);p+=dt/2*f;r+=dt/2*z
  E=np.diag(inner(u,p,u,p))/2+np.sum(r*r+om**2*q*q,axis=1)/2
  return u,p,q,r,W,np.max(abs(E-E0-W))
 a,b,q,r,w,e=run(U.copy(),P.copy(),np.zeros((4,M)),np.zeros((4,M)))
 S=np.concatenate([q*om,r],axis=1); sv=np.linalg.svd(S,compute_uv=False)
 v,p,qq,rr,w2,e2=run(np.zeros_like(U),np.zeros_like(P),q.copy(),-r.copy())
 eta=np.diag(inner(v,p,v,p)); overlap=np.diag(inner(v,p,U,-P)); F=overlap**2/np.maximum(eta,1e-30)
 print(M,np.sum(S*S,axis=1),sv,eta,F,2*(w+w2),max(e,e2))
```
Conclusion : rang 4 dès M2 sur sous-espace choisi, mais restitution directe faible ; M8 améliore fidélité et conditionnement mais réduit énergie. Pas de convergence testée, pas de CI, pas de validation physique. R05E : optimiser couplages et décodeur, comparer contrôle spatial et temporel.