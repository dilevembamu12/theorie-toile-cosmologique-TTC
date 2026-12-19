# R03A — Stabilité spectrale
Références v2 relues R07 2f09b0dba4857f3501e4c215d00879331fb8b333, R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c, R02 05792ba8991b76dd710e7a3d20e6fe416172bb85. Réduction témoin périodique, alpha=beta=v=1, lambda=0, c=1, T=w. 
Equation Psi_tt=Psi_ss+(1-|Psi|²)Psi. Solution stationnaire Psi=r exp(iks), k=2π/L, r²=1-k², L>2π. Ecrire perturbation exp(iks)(a+ib). a_tt=a_ss-2k b_s-2r²a ; b_tt=b_ss+2k a_s. Pour p=2πm/L, matrice hermitienne de fréquence carrée [[p²+2r²,2ikp],[-2ikp,p²]]. Valeurs propres p²+r² ± sqrt(r⁴+4k²p²). Mode p=0 : zéro de symétrie globale et mode radial positif. Pour m non nul, positivité équivaut à p²+2r²>4k². Pour winding 1, seuil strict L>π sqrt(10)=9.9345882658. Egalité marginale, stabilité spectrale seulement ; pas preuve de stabilité non linéaire. T découplé a fréquence carrée p²+1.
Benchmark NumPy effectivement exécuté : L=7,8,9,10,20,40 ; minima non nuls de branche basse (m=1..100) respectivement -0.6230383165,-0.2918284558,-0.1013441532,0.0051611305,0.0773340488,0.0234263919. Code :
```python
import numpy as np
for L in [7,8,9,10,20,40]:
 k=2*np.pi/L;r2=1-k*k
 p=2*np.pi*np.arange(1,101)/L
 lo=p*p+r2-np.sqrt(r2*r2+4*k*k*p*p)
 print(L,r2,lo.min(),p[lo.argmin()])
print(np.pi*np.sqrt(10))
```
R03B : intégration PDE avec perturbation locale, convergence, suivi de zéro et winding, bilan de travail. Non exécutée ici. Pas de CI, pas de preuve de particule ni de filament physique. Aucun changement v2/master.
