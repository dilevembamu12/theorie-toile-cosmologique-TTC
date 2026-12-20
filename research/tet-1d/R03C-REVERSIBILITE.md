# R03C — Réversibilité et mémoire
Références v2 relues R07 2f09b0dba4857f3501e4c215d00879331fb8b333, R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c ; R03B cafbc51d876a6b8616f962a4e804bfbc3fda5c2b.
Test effectivement exécuté NumPy N=256, L=20, dt=h/8, A=2. Inversion de toutes les vitesses et du calendrier J(20-t). Verlet réversible. Winding avant 1, après aller 0, après retour 1. Charge Noether maximale absolue aller 1.338845e-14. Erreur RMS conjointe champ/vitesse (unités normalisées) pour bruit complexe RMS eps sur champ final, seed 42 : eps=0,1e-6,1e-4,.001,.01,.1 ; erreurs 3.53633e-14,1.23314e-5,.00123314,.01233149,.12332224,1.2335375 ; winding retour 1 dans ces six cas. Sans vitesses finales (remplacées par zéro), winding retour 0, erreur 1.6620384. Un seul tirage bruit, pas de robustesse statistique. Recouvrement spatial normalisé à eps=.1 vaut .99012676 mais ne mesure pas les vitesses ; ne pas confondre avec fidélité quantique. Réversibilité du schéma et état complet, pas reconstruction locale ni transport. Zéro continu non certifié.
Code exécuté :
```python
import numpy as np
N=256; L=20; h=L/N; dt=h/8; steps=round(20/dt); x=np.arange(N)*h; k=2*np.pi/L; g=np.exp(-((x-10)/.7)**2/2)
z0=np.sqrt(1-(2*np.sin(k*h/2)/h)**2)*np.exp(1j*k*x); v0=np.zeros(N,complex)
def force(z,t):
 J=2*g*np.sin(np.pi*t/6)**2 if 0<=t<6 else 0
 return (np.roll(z,1)+np.roll(z,-1)-2*z)/h**2+(1-abs(z)**2-J)*z
def winding(z):return round(np.angle(np.roll(z,-1)*z.conj()).sum()/(2*np.pi))
def evolve(z,v,reverse=False):
 z=z.copy();v=v.copy(); qmax=0
 for i in range(steps):
  t=(steps-i)*dt if reverse else i*dt; t1=(steps-i-1)*dt if reverse else (i+1)*dt
  v+=dt/2*force(z,t);z+=dt*v;v+=dt/2*force(z,t1)
  qmax=max(qmax,abs(h*np.imag(np.vdot(z,v))))
 return z,v,qmax
z,v,q=evolve(z0,v0);print('forward',winding(z),q)
rng=np.random.default_rng(42); noise=rng.normal(size=N)+1j*rng.normal(size=N);noise/=np.sqrt(np.mean(abs(noise)**2))
for eps in [0,1e-6,1e-4,1e-3,1e-2,.1]:
 a,b,_=evolve(z+eps*noise,-v,True);print(eps,winding(a),np.sqrt(np.mean(abs(a-z0)**2+abs(b)**2)),abs(np.vdot(z0,a))**2/(np.vdot(z0,z0).real*np.vdot(a,a).real))
a,b,_=evolve(z,np.zeros_like(v),True);print('no velocity',winding(a),np.sqrt(np.mean(abs(a-z0)**2+abs(b)**2)))
```
Suite R04 : observabilité partielle, famille d'états inconnus, encodage et contrôle local. Pas de CI ni validation physique.