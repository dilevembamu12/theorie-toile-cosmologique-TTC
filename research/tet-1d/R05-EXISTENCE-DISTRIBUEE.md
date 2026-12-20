# R05 — Existence distribuée et causalité
Références v2 relues intégralement R07 2f09b0dba4857f3501e4c215d00879331fb8b333, R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. TH06 : caractéristiques nulles. M0 local : deux états identiques sur domaine de dépendance de B donnent mêmes observables B ; fond distribué commun ne change pas ce résultat. M1 : état prépartagé, reconstruction locale possible si données et ressources suffisantes déjà présentes, aucun nouveau choix distant transmis. M2 : métrique hypothétique avec distance optique intrinsèque ell ; temps minimal ell/c dans cas ultrastatique, non dérivé de v2. M3 : couplage non local nouveau, exemple H=(g/2)(qA-qB)^2, différence initiale delta qA entraîne delta qB(t)=g delta qA t²/2+O(t^4) pour vitesses initiales égales ; violation causalité métrique initiale si séparation spatiale. Hamiltonien positif pour g>0, cela ne suffit pas à assurer covariance.
Benchmark exécuté via conteneur Python NumPy : onde linéaire Goldstone (approximation du canonique), anneau L=80, perturbation initiale compacte rayon 1, vitesse nulle, B=30. Solution exacte d'Alembert périodique. t=0,10,28,29,29.5,30,31,40 : différence 0,0,0,0,.2109375,.5,0,0. Front à 29, aucune information nouvelle avant. 
Benchmark auxiliaire de focalisation unitaire (pas dynamique TTC) : N=16,64,256,1024 ; poids local initial et après phase locale =1/N ; après FFT globale et permutation =1, norme carrée=1. Poids normé abstrait, ni énergie TTC ni probabilité quantique postulée. FFT globale n'est pas une commande locale. 
Code effectivement exécuté :
```python
import numpy as np
L=80.; a=1.; B=30.
def bump(x):
 d=(x+L/2)%L-L/2
 return np.maximum(0,1-(d/a)**2)**3
for t in [0,10,28,29,29.5,30,31,40]:
 print(t,.5*(bump(B-t)+bump(B+t)))
for N in [16,64,256,1024]:
 j=np.arange(N);u=np.exp(2j*np.pi*j/N)/np.sqrt(N);target=N//2
 y=np.roll(np.fft.fft(u,norm='ortho'),target-1)
 local=u.copy();local[target]*=np.exp(1j*.7)
 print(N,abs(u[target])**2,abs(local[target])**2,abs(y[target])**2,np.linalg.norm(y)**2)
```
Bilan : existence, lisibilité, commande et concentration sont quatre propriétés distinctes. Reconstruction locale prépartagée ne prouve pas transfert d'énergie ou unicité de l'objet. R05A : focalisation par commandes locales, budget énergétique, durée et dépendance à la distance. Pas de CI ni validation physique.