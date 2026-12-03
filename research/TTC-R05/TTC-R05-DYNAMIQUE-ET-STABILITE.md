# TTC-R05 — Dynamique, stabilité et conservation
## Périmètre
Suite de R01–R04. Modèle minimal en Minkowski, X=Γ cosΦ, Y=Γ sinΦ, T réel; D=X²+Y²−v², τ=T−w. U=αD²/4+βτ²/2+λτD. Conditions de référence β>0, A=α−2λ²/β>0, v>0. Les expériences utilisent une dimension spatiale périodique, des unités adimensionnées et des paramètres choisis pour tester le code, non calibrés sur des données physiques.

## Équations et énergie
Pour u=(X,Y,T), l'action canonique donne ü−Δu=−∇_u U, où ∇U=(X(αD+2λτ),Y(αD+2λτ),βτ+λD).
H=|u̇|²/2+|∇u|²/2+U. U=β(τ+λD/β)²/2+AD²/4≥0.
∂_t H+div S=0 avec S=−Σ_a u̇_a∇u_a. E=∫H est conservée sous frontières périodiques ou flux nul. La symétrie U(1) implique densité de charge j⁰=X Ẏ−Y Ẋ, flux spatial j=Y∇X−X∇Y et ∂_t j⁰+div j=0. Le signe global du courant est conventionnel. Ces identités supposent des solutions suffisamment régulières.

## Stabilité et absence de relaxation
Dans le système homogène ou sur un réseau périodique fini connecté, l'énergie non négative et coercive dans les champs et les vitesses s'annule exactement sur la variété compacte des vides uniformes au repos. Pour tout voisinage de cette variété, l'infimum énergétique sur son complément est strictement positif (compacité des sous-niveaux et continuité). La conservation fournit ainsi une stabilité orbitale de Lyapunov du système continu en temps. Elle ne fournit ni stabilité autour d'une phase individuelle ni convergence asymptotique, ni une preuve de stabilité globale des PDE en 3D. Sur le réseau fini, la coercivité et la conservation empêchent l'explosion en temps fini de l'ODE exacte.
Contre-exemple exact homogène : X=r cos(Ωt), Y=r sin(Ωt), T=w−λ(r²−v²)/β avec r²=v²+Ω²/A. Pour Ω arbitrairement petit, la trajectoire commence arbitrairement proche d'un vide fixe et atteint une phase opposée à t=π/|Ω|. La distance à l'ensemble des vides reste petite. Charge non nulle et énergie constante interdisent la relaxation vers un vide statique. La positivité du spectre R04 ne prouve donc pas la convergence.

## Discrétisation variationnelle et simulation
Sur N points périodiques, E_h=Δx Σ_i [|p_i|²/2+|(u_{i+1}−u_i)/Δx|²/2+U(u_i)].
a_i=Δ_h u_i−∇U(u_i) avec Δ_h u_i=(u_{i+1}+u_{i−1}−2u_i)/Δx². ∂E_h/∂u_i=−Δx a_i. Le système semi-discret conserve exactement E_h et Q_h=ΔxΣ_i(X_i p_Yi−Y_i p_Xi).
Velocity-Verlet : p_half=p+Δt a(u)/2; u_new=u+Δt p_half; p_new=p_half+Δt a(u_new)/2. Schéma symplectique et réversible; conservation de Q_h en arithmétique exacte par invariance de rotation des sous-pas; E_h n'est pas exactement conservée par l'intégrateur.
Dispersion linéaire : ω_h²=m²+4sin²(kΔx/2)/Δx². Une condition suffisante stricte pour les modes oscillants du vide stable est Δt<2/sqrt(4/Δx²+m_max²). À ω=0, une dérive linéaire reste possible; à la frontière de stabilité, une croissance séculaire peut apparaître. La borne n'est pas universelle pour les champs non linéaires. Le simulateur ne l'impose pas automatiquement; choisir Δt avec prudence et vérifier les résidus et le raffinement. Le test spatial mesure l'erreur de l'opérateur sur sin(3x), pas une convergence spatiale complète de solutions PDE.

## Prototype séparé pour KontEx
E_G=Σ_i U(u_i)+1/2 Σ_{arêtes uniques} w_ij |u_i−u_j|², w_ij≥0, graphe non orienté. Les arêtes parallèles sont additives. La dynamique de descente du gradient du temps algorithmique s, du/ds=−∇E_G, satisfait dE_G/ds=−||∇E_G||². Armijo impose une décroissance suffisante à chaque pas accepté. Sur les sous-niveaux compacts d'un graphe fini, le gradient est Lipschitz et les pas de backtracking sont minorés positivement pour un pas initial fixe; dans l'idéal mathématique, la norme du gradient tend vers zéro pour une suite infinie de pas acceptés. Le code est borné par max_iter et un budget de backtracking, et renvoie un statut de stationnarité, pas de minimum global. La précision flottante peut faire échouer la recherche de pas.
Contre-exemple : tous les nœuds sur X=Y=0, T=w+λv²/β, donnent ∇E_G=0 et énergie positive. Sur un graphe connecté sans sources, les minima globaux sont exactement les vides uniformes, qui n'encodent aucune vérité sémantique. La méthode ne constitue pas un détecteur d'hallucinations. Le choix des sources, des contraintes, des poids sémantiques et du modèle de tension reste ouvert pour les étapes KontEx. Pas de modification du dépôt KontEx.

## Reproduction et résultats
Python 3.13.5, NumPy 2.3.5, SymPy 1.14.0. Exécuter dans ce dossier :
    python -m pip install -r requirements.txt
    python -m unittest -v test_dynamics
    python run_benchmark.py
16 tests réussis initialement puis reproduits lors de la reprise du 3 décembre 2026 (0,920 s à la seconde exécution). Les valeurs du benchmark ont été reproduites à l'identique dans le même environnement : erreur relative maximale E=0,00012716847179047 sur 2000 pas; erreur absolue maximale Q=8,881784197001252e−16; ratios temporels 4,015 et 4,049; ratios du Laplacien 3,965 et 3,991; relaxation sur 16 nœuds en 236 pas acceptés, E finale=1,4798138375429796e−14, norme du gradient=9,375012791109848e−8. Les journaux initialement produits sont conservés. Une reproduction locale n'est pas une validation indépendante. Pas de CI distante ni de preuve de convergence non linéaire générale ou de simulation cosmologique 3D.
Prochaine étape : TTC-R06, symétries et Noether.
