# R02 — Archéologie TET
2026-12-19. TTC v2 vérifiée : R07 blob 2f09b0dba4857f3501e4c215d00879331fb8b333, R13 blob 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. P01–03, TH06 : modèle local 4D ; aucun substrat 1D ni transducteur de matière dérivé.
## Matrice
- Russell 1834 → KdV 1895 → Zabusky/Kruskal 1965 → solitons optiques : stabilité de forme ; pas identité matérielle. Allen 1998 doi:10.1088/0031-8949/57/3/016.
- Helmholtz 1858 → Kelvin 1867 : vortex et topologie ; théorie atomique abandonnée, ne pas réhabiliter l'éther. https://journals.ametsoc.org/view/journals/mwre/149/10/MWR-D-20-0426.1.xml
- Holographie et optique cohérente : reconstruction de champ, pas reconstruction de matière ni accès intégral en chaque point.
- Bennett et al. 1993 : transfert d'état avec intrication et communication classique, doi:10.1103/PhysRevLett.70.1895.
- Fink/Fort 2017 : miroirs de retournement temporel et frontières temporelles, doi:10.1140/epjst/e2016-60258-8 ; refocalisation, pas communication instantanée. Action globale simultanée présupposée pour miroir temporel.
## Contrefactuel
Convergence hypothétique entre contrôle des vortex, optique cohérente, transduction et correction d'erreurs. Aucun élément ne démontre qu'une bifurcation historique aurait permis de découvrir un substrat cosmologique. Les disciplines ont déjà convergé dans plusieurs domaines modernes.
## Benchmark exécuté
NumPy, N=8,32,128 ; a_j=exp(2πij/N)/sqrt(N), F_kj=exp(-2πikj/N)/sqrt(N). F a=e_1. Probabilité initiale au site 1 : 0.125,0.03125,0.0078125 ; finale ~1 ; fidélité inverse ~1. Transformation unitaire globale prescrite, pas locale, pas modèle de durée, pas preuve de téléportation. Code reproductible :
```python
import numpy as np
for N in [8,32,128]:
    j=np.arange(N)
    a=np.exp(2j*np.pi*j/N)/np.sqrt(N)
    F=np.exp(-2j*np.pi*np.outer(j,j)/N)/np.sqrt(N)
    b=F@a
    print(N,abs(a[1])**2,abs(b[1])**2,abs(np.vdot(a,F.conj().T@b))**2)
```
## Suite
R03 : configuration localisée et phase slip dans modèle cartésien TTC v2 réduit 1D ; calculer énergie, winding et réversibilité, sans assimiler winding à matière. Priorité au contrôle local et au coût de préparation. R02 inventaire initial, non exhaustif. Pas de CI ni expérience physique.
