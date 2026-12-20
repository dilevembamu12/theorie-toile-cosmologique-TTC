# R05E — Contrôle inverse local
R07/R13 v2 relus intégralement, blobs 2f09b0dba4857f3501e4c215d00879331fb8b333 et 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. R05D blob 45665460462fb576813ab9922cfbf5c4bf9804c3. Benchmark distinct : mode radial linéaire discret, impulsions locales externes, propagation libre exacte par FFT (outil de calcul, pas action globale physique). 32 combinaisons aléatoires normalisées d'une base de quatre paquets, QR énergétique. Cible centre 30. SVD tronquée à .001 sigma_max. Résultats exécutés, sites indices, durée, rang, erreur moyenne/max, fidélité moyenne, somme carrés impulsions moyenne, énergie relative moyenne :
[100] 10 22 .954275 .992755 .088890 231.22967 .088890
[100] 25 43 .709321 .712463 .496861 104.45914 .496861
[100] 50 74 .707265 .707430 .499776 21.10270 .499776
[75] 10 22 .756810 .806241 .426753 248.92318 .426753
[75] 25 43 .741810 .775713 .449454 1485.49668 .449454
[75] 50 74 .746495 .790411 .442349 1847.73559 .442349
[65,75,85] 10 64 .485257 .497827 .764475 24.65247 .764475
[65,75,85] 25 104 .380402 .397009 .855238 101.22223 .855238
[65,75,85] 50 165 .300277 .312793 .909760 46.93459 .909760
[65,70,75,80,85] 10 74 .219597 .320840 .948113 60.47106 .948113
[65,70,75,80,85] 25 114 .171659 .248332 .968261 62.30535 .968261
[65,70,75,80,85] 50 174 .137602 .199977 .979563 11.56511 .979563
Code exécuté :
```python
import numpy as np
rng=np.random.default_rng(42)
N=200; h=.4; L=N*h; x=np.arange(N)*h; d=x-30; env=np.exp(-d*d/8)
U=np.array([env*np.cos(k*d+p) for k in [1,2] for p in [0,np.pi/2]])
P=np.array([-env*(np.sqrt(k*k+2)*np.sin(k*d+p)+k/np.sqrt(k*k+2)*d/4*np.cos(k*d+p)) for k in [1,2] for p in [0,np.pi/2]])
w=np.sqrt(2+4*np.sin(np.pi*np.fft.fftfreq(N))**2/h**2)
def state(u,p):return np.concatenate([np.fft.ifft(np.fft.fft(u,axis=-1)*w,axis=-1).real,p],axis=-1)*np.sqrt(h)
Y=state(U,P).T; Y=np.linalg.qr(Y)[0]; a=rng.normal(size=(4,32)); a/=np.linalg.norm(a,axis=0); target=Y@a
for sites in [[100],[75],[65,75,85],[65,70,75,80,85]]:
 for T in [10,25,50]:
  cols=[]
  for j in sites:
   b=np.zeros(N);b[j]=1/np.sqrt(h); B=np.fft.fft(b)
   for t in np.linspace(0,T,101):
    cols.append(state(np.fft.ifft(B*np.sin(w*t)/w).real,np.fft.ifft(B*np.cos(w*t)).real))
  H=np.array(cols).T; Q,s,V=np.linalg.svd(H,full_matrices=False); keep=s>1e-3*s[0]; coef=(V[keep].T/s[keep])@(Q[:,keep].T@target); out=H@coef; err=np.linalg.norm(out-target,axis=0); F=np.sum(out*target,axis=0)**2/np.maximum(np.sum(out*out,axis=0),1e-30)
  print(sites,T,keep.sum(),err.mean(),err.max(),F.mean(),np.mean(np.sum(coef**2,axis=0)),np.mean(np.sum(out*out,axis=0)))
s=np.array([.19930474,.18538315,.05597335,.05543318]); C=np.diag(s); noise=rng.normal(size=a.shape); noise/=np.linalg.norm(noise,axis=0)
for eps in [0,1e-4,1e-3,1e-2]:
 ah=np.linalg.solve(C,C@a+eps*noise); print(eps,np.max(np.linalg.norm(ah-a,axis=0)),eps/s.min())
```
Décodeur synthétique diagonal utilisant seulement spectre R05D M2, pas matrice réelle : erreurs max 1.57e-16,.00177532,.0177532,.177532 ; bornes eps/smin. Pas de chaîne capture-restitution intégrée. Energie cible .5, travail net des impulsions = énergie finale (canal initial vide), somme carrés coefficients proxy effort non énergie ni travail brut. F=énergie relative ici car projection orthogonale tronquée. Symétrie réflexion pour site unique, limite de contrôlabilité. Pas de convergence, contrôle borné, optimisation de couplage mémoire ou CI. R05F : intégrer matrice capture réelle, bruit indépendant, contraintes de commande et bilan travail brut, convergence.