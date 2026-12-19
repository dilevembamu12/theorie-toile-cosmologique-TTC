# R03 — Enroulement et passage par zéro
Références v2 relues : TTC-R02 blob 05792ba8991b76dd710e7a3d20e6fe416172bb85 ; TTC-R13 blob 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. Espace cible contractile, vide S1, winding défini seulement hors zéro. Derrick interdit soliton statique ponctuel canonique 3D sous hypothèses usuelles.
Réduction témoin sur anneau L=20, unités normalisées, alpha=beta=v=1, lambda=0, T=w constant, coefficient de section normalisé à 1. Chemin prescrit Psi_a(s)=(1-a)exp(2πis/L)+a, 0≤a≤1. Winding 1 avant a=.5, indéfini à .5 (zéro à L/2), 0 après. Inversion du chemin restaure exactement la configuration initiale. Ce n'est pas une solution dynamique ni un nœud matériel.
E(a)=2π²(1-a)²/L+3L a²(1-a)²/2, énergie statique le long du chemin. Énergie au zéro 2.1217403 ; énergie initiale .9869604 ; maximum du chemin non nécessairement au zéro, aucune barrière minimale calculée. Contrôle externe et bilan de travail à établir. Configuration initiale de rayon 1 non stationnaire ; solution stationnaire candidate de rayon sqrt(1-(2π/L)^2) pour L>2π, stabilité à vérifier.
Benchmark exécuté localement NumPy, N=128,512,2048. N=2048 : a=0,.25,.5,.75,1 ; E=.986959666,1.609852312,2.121739916,1.116372479,0 ; winding 1,1,indéfini,0,0 ; min amplitude 1,.5,~0,.5,1. Convergence de quadrature, pas intégration PDE.
Code reproductible :
```python
import numpy as np
for N in [128,512,2048]:
 s=np.arange(N)*20/N; z=np.exp(2j*np.pi*s/20); ds=20/N
 for a in [0,.25,.5,.75,1]:
  p=(1-a)*z+a
  E=np.sum(abs(np.roll(p,-1)-p)**2/(2*ds)+ds*(abs(p)**2-1)**2/4)
  w=np.angle(np.roll(p,-1)*p.conj()).sum()/(2*np.pi) if min(abs(p))>1e-10 else float('nan')
  print(N,a,E,w,min(abs(p)))
```
R03A prochaine étape : stabilité spectrale de la configuration stationnaire, puis contrôle dynamique local avec bilan énergétique. Pas de CI ni validation physique. Ne pas confondre inversion d'un chemin prescrit et récupération d'un état inconnu.