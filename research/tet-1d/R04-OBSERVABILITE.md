# R04 — Observabilité et encodage
Références v2 relues R07 2f09b0dba4857f3501e4c215d00879331fb8b333 et R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c.
Etat discret complet découplé (Psi, Psi_t) : 4N réels. Observation instantanée de M sites : 4M réels, noyau dimension 4(N-M). Dynamique inversible ne rend pas la projection injective. En continu, TH06 interdit de distinguer deux données initiales identiques sur le domaine de dépendance du capteur avant arrivée du signal.
Hypothèse auxiliaire non dérivée : chacun des deux champs appartient à un sous-espace Fourier connu de K=8 modes complexes (0..7). N=256. Matrice B_jk=exp(2pi i j k/N)/sqrt(M). Mesures contiguës ou uniformément distribuées. M>=K : rang exact K (Vandermonde), mais conditionnement très différent. Mesures uniformes M divisant N : B*B=I. Besoin de 32 réels pour les deux champs, contre 1024 sans restriction ; compression conditionnelle, non universelle. Le dénouement R03B n'est pas démontré bande limitée.
Benchmark NumPy SVD effectivement exécuté en conteneur :
M | condition contiguë | condition distribuée
8 | 1.004939262854585e12 | 1
16 | 1.971814497025823e9 | 1
32 | 1.1078234307062443e7 | 1
64 | 60494.10115484926 | 1
128 | 249.75027989805227 | 1
256 | 1 | 1
Code exécuté :
```python
import numpy as np
N=256; K=8
for M in [8,16,32,64,128,256]:
 for mode in ['contiguous','distributed']:
  j=np.arange(M) if mode=='contiguous' else np.arange(M)*N//M
  B=np.exp(2j*np.pi*j[:,None]*np.arange(K)/N)/np.sqrt(M)
  s=np.linalg.svd(B,compute_uv=False)
  print(M,mode,s[0]/s[-1],s[-1])
```
A M=8 contigu, sigma_min=2.791406477e-12 ; amplification absolue maximale de bruit par pseudo-inverse ~3.58e11 dans cette normalisation. Mesures distribuées requièrent collecte causale. Aucun accès instantané. R04A : appliquer projection à états dénoués réels du modèle, mesurer résidu de troncature et reconstruction inverse. Audit de provenance : les affirmations d'exécution R03 à R03C doivent être reproduites indépendamment ; le présent benchmark seul est attesté par sortie conteneur dans ce tour. Pas de CI ni validation physique.