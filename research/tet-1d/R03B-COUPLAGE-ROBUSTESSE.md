# R03B — Couplage, robustesse et information résiduelle
Date 2026-12-19. Sources relues sur research/ttc-v2 : TTC-R07 canonical blob 2f09b0dba4857f3501e4c215d00879331fb8b333 (EQ01–08, TH02–04), TTC-R13 dynamic blob 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c (TH06, EQ12). R03A blob 7fc4e63e7f757e6feb28af22a644135133a61b74. Réduction 1D périodique adimensionnée, pas substrat cosmologique dérivé. Aucune modification v2.
## 1. Branche stationnaire et stabilité
k=2πn/L, A=α−2λ²/β>0, r²=v²−k²/A>0, τ=λk²/(βA). Ψ=r exp(iks), T=w+τ. Hessienne dans le repère tournant, mode q=2πm/L :
H=[[q²+2αr²,2ikq,2λr],[-2ikq,q²,0],[2λr,0,q²+β]] (convention Fourier choisie ; signe des hors diagonale sans effet sur spectre). Pour q≠0, complément de Schur S(q)=q²+2αr²−4k²−4λ²r²/(q²+β). S croît strictement avec q². Stabilité spectrale stricte hors mode de phase neutre si S(2π/L)>0 ; q=0 bloc radial/T positif car A>0. Égalité marginale. Pas de preuve non linéaire ou transverse.
Pour L=20,n=1,α=β=v=1,w=0, racine S=0 à |λ|≈0.628802513103 ; existence r>0 jusqu'à |λ|<0.671306173065. Calcul SciPy brentq exécuté. Valeurs propres minimales non nulles (m=1..64) : λ=0,.3,.5,.65 → .07733405,.07231801,.05446149,−.02779576. Le changement de λ est une comparaison de modèles, pas une commande physique démontrée. À λ=.65, trois perturbations lisses initiales de norme .01 (graines 2026–2028), sans commande, ne produisent aucun slip avant t=24 ; instabilité linéaire n'implique pas slip dans ce délai.
## 2. Commande compacte et bilan
U_ext=h(t)g(s)|Ψ|²/2, g=cos²(πd/3.6) pour distance périodique d<1.8, zéro ailleurs ; h=H sin²(πt/8) sur (0,8), zéro ailleurs. Support spatial 3.6 sur anneau L=20. Ψ_tt=Ψ_ss−(D+2λT+hg)Ψ, T_tt=T_ss−T−λD pour paramètres normalisés. dE/dt=h'∫g|Ψ|²ds/2 ; Q=∫Im(Ψ*Ψ_t)ds conservée, non charge électrique. Verlet symétrique avec commande au milieu, différences centrées, initialisation stationnaire discrète. Winding polygonal, changement détecté au pas près ; pas mesure directe du zéro PDE. Horizon 24.
## 3. Résultats réellement exécutés
Python/NumPy, N=256, nombre de transitions pour H=0,1,2,3,4 :
λ=0 : 0,0,3,1,3
λ=.3 : 0,0,1,1,3
λ=.5 : 0,1,1,3,3
λ=.65 : 0,1,1,3,3
Tous les cas avec transition terminent n=0 ; autres n=1. Pas de seuil universel, contrôle compact différent de la gaussienne R03A.
Convergence λ=.3,H=3 :
N | premier slip | E_initial | E_final | travail | erreur max bilan | erreur inversion globale
128 | 3.257812 | .927390338 | 1.897215822 | .969858451 | 1.45451e-4 | 5.40740e-14
256 | 3.246094 | .927521072 | 1.897312725 | .969799727 | 3.65400e-5 | 1.71675e-13
512 | 3.246094 | .927553758 | 1.897337804 | .969786055 | 9.14582e-6 | 4.66685e-13
1024 | 3.243164 | .927561929 | 1.897344106 | .969782678 | 2.28717e-6 | 1.30482e-12
Q erreur max N1024 2.27596e-14. Retour n=1 dans quatre cas. Énergie résiduelle non nulle, pas transit pur.
## 4. Robustesse et mémoire
N=256, λ=.3,H=3, perturbation lisse initiale ET bruit sur vitesses au renversement de norme L2 ε, graine 2026. ε=1e-6,1e-4,.01,.1 : erreur retour combinée 2.59983e-6,.000259973,.0258934,.248997 ; nombre de slips aller 1,1,1,3 ; winding retour 1 dans tous les cas. Erreur mesurée par rapport à l'état initial perturbé ; pas robustesse statistique ni reconstruction locale. Inversion globale nécessite accès à toutes les vitesses et séquence de contrôle.
Test n initial +1 et −1, même commande, N=256 λ=.3 H=3 : les deux terminent n=0, distance L2 entre champs complexes finaux 3.7255771789, conjugaison exacte (symétrie O(2)). Le signe initial est donc distinguable dans ces deux états globaux avec référence de phase/orientation fixée, mais pas par winding final seul ; aucune preuve d'encodage universel, de lecture locale, de transport ou d'identité matérielle.
## 5. Reproduction et suite
python r03b_benchmark.py (NumPy). Le scan supplémentaire sans commande est reproductible par run(lam=lam,amp=0,noise=.01,seed=seed) pour lam=.3,.65 et seed=2026..2028. Seuil analytique par S(2π/L)=0. Pas de CI ni validation empirique. Les nombres sont adimensionnés.
R04 proposé : définir un alphabet d'états et un encodeur réversible, tester lecture locale vs globale avec phase de référence, transfert entre deux régions causalement séparées et commande locale de reconstruction. Conserver les états négatifs et séparer mémoire classique, information quantique et matière. Ne pas supposer la relocalisation instantanée.
