# R03A — Stabilité spectrale, phase slip dynamique et réversibilité
Date 2026-12-19. Références relues sur research/ttc-v2 : TTC-R02 blob 05792ba8991b76dd710e7a3d20e6fe416172bb85 ; TTC-R13 blob 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. R03 blob 34433f3846ff99802d2a440c46ba74f1b34185d7. Aucun nouveau postulat canonique adopté.
## 1. Réduction
Anneau périodique, section normalisée, unités adimensionnées, alpha=beta=v=1, lambda=0, T=w. Psi_tt=Psi_ss+(1-|Psi|²)Psi. Ce secteur est une réduction du champ classique 4D à symétrie transverse, pas une dérivation de filament primordial. k=2πn/L, r²=1-k²>0, Psi_n=r exp(iks), vitesse temporelle nulle. E_n=L(k²/2-k⁴/4). n est winding, pas nombre de particules.
## 2. Spectre
Perturbation Psi=exp(iks)(r+u+iv), u,v réels. Hessienne pour mode q=2πm/L : diagonale (q²+2r²,q²), hors diagonale (2ikq,-2ikq). Fréquences au carré q²+r² ± sqrt(r⁴+4k²q²). Le champ T découplé a omega²=q²+1. q=0 : mode neutre U(1), mode radial 2r². Pour q non nul, positivité stricte équivaut à q²+2r²>4k² ; minimum q=2π/L. Pour n=1, L>π sqrt(10)=9.9345882658. Égalité marginale, pas conclusion non linéaire. L=8,9,10,12,20 : branche basse m=1 respectivement -0.29182846,-0.10134415,0.00516113,0.09033230,0.07733405. Pas de preuve de stabilité non linéaire globale ni 3D.
## 3. Commande externe
Ajouter U_ext=0.5 h(t)g(s)|Psi|², g gaussienne centrée s=0 de largeur .7 en distance périodique minimale (queues non nulles, pas support compact), h=H sin²(πt/8) pour 0<t<8, nul sinon. Psi_tt=Psi_ss+(1-|Psi|²-hg)Psi. Candidat de commande prescrit, pas dispositif laser ni couplage physique dérivé. Préserve U(1) mais permet phase slip. Bilan dE/dt=0.5 h'(t) intégrale g|Psi|² ds. Énergie inclut U_ext ; travail signé.
## 4. Benchmark exécuté
Python/NumPy, différences centrées périodiques, état stationnaire discret exact, velocity Verlet avec h au milieu du pas, dt=.15 dx pour les cas présentés, horizon 24. Winding polygonal échantillonné, changement indique traversée de zéro dans interpolation continue entre configurations (temps détecté au pas près), min amplitude échantillonnée non preuve de zéro exact PDE.
N=256 : H=0,1 aucun slip, n final 1 ; H=2 un slip à 6.445312 ; H=3 un à 3.375 ; H=4,5,6,8 trois slips 1→0→1→0. H>=2 testés n final 0. Pas de seuil universel ni monotonicité déduits.
Convergence H=3 :
N | t premier slip | E_initial | E_final | travail | max erreur bilan | erreur inversion
128 | 3.375 | .938077287 | 1.827461663 | .889494701 | 1.41764e-4 | 5.60618e-14
256 | 3.375 | .938211240 | 1.827622114 | .889438363 | 3.53275e-5 | 1.69846e-13
512 | 3.369141 | .938244731 | 1.827662341 | .889424475 | 8.82510e-6 | 4.79165e-13
1024 | 3.366211 | .938253104 | 1.827672406 | .889421018 | 2.20580e-6 | 1.34693e-12
Bilan converge ~ordre 2. Efinal non nulle : état dénoué excité, pas vide ni onde pure à c. Tests assert réussis. Reproduction : python r03a_benchmark.py (NumPy). Pas de CI distante.
## 5. Inversion
À t=24, inverser toutes les vitesses de champ, puis rejouer le contrôle en ordre inverse pendant 24. Retour à l'état initial et vitesses nulles à erreur L2 combinée ~1.35e-12 à N=1024. Ceci teste la symétrie temporelle du schéma et du modèle, avec accès global exact à toutes les données ; pas une reconstruction locale, pas un décodage d'état inconnu, pas une preuve de robustesse. L'erreur de retour du champ sans inversion à N=1024 est ~5.4765.
## 6. Gates
G1 stationnarité analytique : PASS conditionnel ; G2 spectre : PASS conditionnel ; G3 phase slip sous commande externe : PASS numérique dans ce modèle ; G4 bilan énergétique : PASS convergence ; G5 inversion globale : PASS numérique ; G6 préservation d'identité sous commande locale seule : OPEN ; G7 lambda non nul, stabilité transverse, paramètres physiques : OPEN. R03A n'établit aucune matière ni transit.
Suite R03B : comparer couplage lambda non nul, impulsions compactes, perturbations initiales et bruit de renversement ; identifier observables de code de phase dans l'état dénoué, puis R04 contrôle et encodage réversible. Ne pas modifier master/v2.
