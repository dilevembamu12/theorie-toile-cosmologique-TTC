# R05G — Optimisation bornée régularisée
Références v2 relues intégralement R07 2f09b0dba4857f3501e4c215d00879331fb8b333 et R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c.
Benchmark destination isolée, pas de capture intégrée ni bruit. L80, cinq profils gaussiens largeur .6 normalisés par intégrale, impulsions espacées .5, T50. Borne ±.5 sur impulsion intégrée, non force continue. 24 optimisations et 24 comparaisons exécutées via NumPy/SciPy. Colonnes h, méthode, erreur moyenne/max, fidélité moyenne, énergie relative, effort quadratique moyen, amplitude max:
.4 clip .552513665 .720925810 .732790129 1.138246609 13.37760115 .5
.4 bounded .184213825 .202440198 .965657308 .962512052 1.745819167 .497713386
.2 clip .122485210 .247325838 .981176296 .976951763 3.680956627 .5
.2 bounded .101550540 .153043710 .988693947 .986293574 1.332611520 .471291151
.1 clip .237708563 .308888415 .941877998 .965591143 7.156759589 .5
.1 bounded .179902662 .198763709 .967238540 .963665031 1.978352637 .499873318
23 solveurs status3 (solution non contrainte déjà admissible), 1 status1 optimalité 9.013e-9. Pas de convergence démontrée; QR recalibré par résolution. Effort quadratique non travail brut. Code exécuté:
```python
import numpy as np
from scipy.optimize import lsq_linear
rng=np.random.default_rng(42); A=rng.normal(size=(4,8)); A/=np.linalg.norm(A,axis=0)
for h in [.4,.2,.1]:
 N=round(80/h); x=np.arange(N)*h; d=x-30; env=np.exp(-d*d/8); w=np.sqrt(2+4*np.sin(np.pi*np.fft.fftfreq(N))**2/h**2)
 def state(u,p):return np.sqrt(h)*np.concatenate([np.fft.ifft(np.fft.fft(u,axis=-1)*w,axis=-1).real,p],axis=-1)
 U=np.array([env*np.cos(k*d+ph) for k in [1,2] for ph in [0,np.pi/2]]); P=np.array([-env*(np.sqrt(k*k+2)*np.sin(k*d+ph)+k/np.sqrt(k*k+2)*d/4*np.cos(k*d+ph)) for k in [1,2] for ph in [0,np.pi/2]])
 Y=np.linalg.qr(state(U,P).T)[0]@A; cols=[]
 for s in [26,28,30,32,34]:
  b=np.exp(-((x-s+40)%80-40)**2/(2*.6**2)); b/=h*b.sum(); B=np.fft.fft(b)
  for t in np.linspace(0,50,101):cols.append(state(np.fft.ifft(B*np.sin(w*t)/w).real,np.fft.ifft(B*np.cos(w*t)).real))
 H=np.array(cols).T; Q,S,V=np.linalg.svd(H,full_matrices=False); keep=S>1e-3*S[0]; raw=(V[keep].T/S[keep])@(Q[:,keep].T@Y); clip=np.clip(raw,-.5,.5)
 G=np.vstack([H,.03*np.eye(H.shape[1])]); cmds=[]; opt=[]
 for y in Y.T:
  r=lsq_linear(G,np.r_[y,np.zeros(H.shape[1])],bounds=(-.5,.5),tol=1e-8,lsq_solver='exact');cmds.append(r.x);opt.append((r.status,r.optimality))
 for name,c in [('clip',clip),('bounded',np.array(cmds).T)]:
  z=H@c; e=np.linalg.norm(z-Y,axis=0); f=np.sum(z*Y,axis=0)**2/np.sum(z*z,axis=0);print(h,name,e.mean(),e.max(),f.mean(),np.mean(np.sum(z*z,axis=0)),np.mean(np.sum(c*c,axis=0)),np.max(abs(c)))
 print('solver',opt)
```
R05H : réintégrer capture réelle et bruit, travail chronologique, cible physique commune et convergence, contraintes actives. Pas de CI ni validation physique.