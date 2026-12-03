# TTC-R — Spécification canonique de référence, phase 1 (v0.1.0-research)
Date : 2026-12-03. Statut : référence interne de la branche research/ttc-v2 pour les recherches ultérieures ; non validée expérimentalement. Ne remplace pas le White Paper historique sur master.
Sources : R01 (axiomes et dimensions), R02 (géométrie), R03 (potentiel), R04 (spectre), R05 (dynamique), R06 (Noether). Voir TRACEABILITY.md et REGISTER.md. Les choix de modèle sont des postulats, les résultats analytiques sont conditionnels aux hypothèses, et les tests ne prouvent pas l'adéquation au monde physique.

## 1. Postulats
P01 : espace-temps lorentzien 4D de signature (-+++), métrique g fixée et suffisamment régulière ; Minkowski pour le spectre et les expériences de phase 1. Aucune émergence de g n'est supposée.
P02 : trois champs scalaires réels u=(X,Y,T) à valeurs dans R³. Ψ=X+iY=Γ exp(iΦ), Γ≥0, Φ modulo 2π si Γ>0. À Γ=0 toutes les phases désignent le même point.
P03 : action locale à dérivées premières, métrique cible euclidienne I, invariance globale O(2) sur (X,Y). Aucune jauge dynamique dans le modèle canonique.
P04 : potentiel U_R ci-dessous ; paramètres réels avec β>0, αβ>2λ², vΓ>0. T et vT sont réels, λ peut avoir les deux signes. Le zéro du potentiel est choisi au vide ; en gravitation ce choix n'est pas une opération physiquement neutre.
P05 : les résultats de conservation intégrale supposent des solutions régulières et les conditions aux limites appropriées. Les résultats de stabilité du réseau fini ne sont pas extrapolés aux PDE 3D.
P06 : les paramètres doivent être calibrés et les observables indépendantes testées ; une simulation n'est pas une validation empirique. Les applications de graphe sont distinctes des hypothèses physiques.

## 2. Conventions
c=ℏ=1, indices μ,ν=0..3, a=1..3, sommation répétée. □=∇_μ∇^μ=-∂_t²+Δ en Minkowski. ∇ désigne la dérivée covariante sur l'espace-temps ou le gradient spatial selon les indices. g_{μν} est la métrique d'espace-temps, G_W celle de l'espace cible, G_N la constante de Newton, e_g le couplage de jauge éventuel (g dans R06). Tension T, température thermodynamique ϑ (Θ dans certaines réponses antérieures), tenseur énergie-impulsion Θ^{μν}. v=vΓ, w=vT, τ=T−w, D=X²+Y²−v², A=α−2λ²/β (ne pas confondre avec A_μ). B,C : coefficients du potentiel réduit de R03. C_μ : dérivée de phase jaugée. t temps physique, s_alg temps algorithmique, s=Γ² dans R03. q(T) coefficient de métrique étendue, non retenu dans la référence. Dimensions : [X,Y,T,Γ,v,w,A_μ]=E ; [Φ,α,e_g]=1 ; [β,B,d]=E² ; [λ]=E ; [D,h,s]=E² ; [A]=1 ; [C,U,L,Θ^{μν}]=E⁴ ; [∂]=E ; [x,t]=E⁻¹ ; [G_N,q]=E⁻² ; [j^μ]=E³ ; [Q]=1 ; [g_{μν}]=1 en coordonnées cartésiennes naturelles ; [F_{μν}]=E². La température ϑ a dimension E lorsque k_B=1.

## 3. Action de référence
F01 (formule, non ID anomalie ; identifiant complet EQ01) :
$$S_R=\int d^4x\sqrt{-g}\mathcal L_R,\qquad \mathcal L_R=-\frac12\sum_a g^{\mu\nu}\partial_\mu u_a\partial_\nu u_a-U_R.$$
EQ02 :
$$U_R=\frac\alpha4D^2+\frac\beta2\tau^2+\lambda\tau D=\frac\beta2(\tau+\lambda D/\beta)^2+\frac A4D^2.$$
EQ03 : E_a=□u_a−∂_a U_R=0, gradient du potentiel (X(αD+2λτ),Y(αD+2λτ),βτ+λD). En plat, ü=Δu−∇_u U_R.
EQ04 : ds_W²=dX²+dY²+dT²=dΓ²+Γ²dΦ²+dT² dans la carte Γ>0. Cible plate et régulière ; la singularité polaire est coordonnée.
TH01 : U_R≥0 et coercif sur R³ ; ensemble des minima Γ=v,T=w, cercle S¹. Preuve : EQ02 et A,β>0 ; toute suite à norme divergente fait diverger au moins un des carrés. Le secteur historique U_0 n'est pas identique à U_R à paramètres fixés. Pour β≠0, R03 donne la forme générale F(s)=As²/4−Bs/2+C ; classifier les cas limites séparément.
TH02 : π₁ du vide = Z ; winding entier pour boucles fermées évitant Γ=0. Cible totale contractile ; aucun spin demi-entier n'est dérivé. Derrick exclut les solitons ponctuels statiques non triviaux d'énergie finie en 3D plate sous les hypothèses de R02 ; pas les solutions temporelles ou gravitationnelles.
EQ05 : au vide X=v,Y=0,T=w, H=[[2αv²,0,2λv],[0,0,0],[2λv,0,β]]. Pour a=2αv²,b=β,c=2λv, m±²=(a+b±sqrt((a−b)²+4c²))/2, m0²=0 ; θ=atan2(2c,a−b)/2 hors dégénérescence.
TH03 : deux masses carrées positives et un Goldstone scalaire dans le domaine strict. ω_i²=k²+m_i² en fond constant plat. En dehors du domaine, une masse carrée négative signale une instabilité de certaines perturbations, pas une propagation supraluminique. Courbure du potentiel réduit ≠ masse dynamique en général ; voir R04.
EQ06 : Θ^{μν}=Σ_a∂^μu_a∂^νu_a+g^{μν}L, ∇_μΘ^{μν}=Σ_a E_a∂^νu_a. En plat H=Σ_a(u̇_a²+|∇u_a|²)/2+U_R, S=−Σ_a u̇_a∇u_a. ∂_t H+div S=0 sur solution.
EQ07 : j^μ=Y∂^μX−X∂^μY=−Γ²∂^μΦ, div j=YE_X−XE_Y, Q=∫(X Ẏ−Y Ẋ)d³x. Q est signée et n'est pas la charge électrique ou la probabilité par définition.
TH04 : E et Q conservées sur solution en plat à flux nul ou frontières périodiques. En courbe, divergence covariante n'implique pas une énergie globale ; un Killing k permet le courant Θ^{μν}k_ν. Poincaré est une symétrie de l'action en Minkowski, pas de toute solution ni de toute frontière.
TH05 : le vide uniforme au repos est une variété orbitalement stable pour l'ODE homogène et le réseau fini connecté exact, par coercivité et conservation. Il n'y a pas convergence asymptotique garantie ; solution tournante de R05. Aucune preuve de stabilité PDE globale 3D.

## 4. Schémas numériques de référence
EQ08 : réseau périodique 1D, Δ_h u_i=(u_{i+1}+u_{i−1}−2u_i)/Δx², E_h=Δx Σ_i (|p_i|²/2+|(u_{i+1}−u_i)/Δx|²/2+U_R(u_i)). a_i=−(1/Δx)∂_{u_i} E_h. Velocity-Verlet symplectique et réversible ; Q_h conservée en arithmétique exacte ; E_h seulement approximativement par intégrateur. Borne linéaire stricte Δt<2/sqrt(4/Δx²+m_max²), pas une garantie non linéaire universelle.
EQ09 : graphe non orienté à poids non négatifs, E_G=Σ_i U_R(u_i)+1/2 Σ_{arêtes uniques} w_ij||u_i−u_j||². Relaxation du temps algorithmique du/ds_alg=−∇E_G, dE_G/ds_alg=−||∇E_G||². Armijo ; stationnarité ≠ minimum. Sans sources sémantiques les minima sont uniformes sur composantes connexes. Il ne s'agit pas d'un détecteur de vérité.

## 5. Extensions candidates séparées
R02 : K_R=Γ²(1+q(T)Γ²), q(T)=κ/M² exp[ξ(T−w)/M], M>0, κ≥0 ; métrique cible régulière. Même spectre au vide constant, interactions différentes. Non adoptée. K=Γ² exp[ξ(T−w)/M] est singulier à Γ=0 pour ξ≠0 ; MCW-2 K=Γ²+γT n'est pas globalement positif pour T réel, γ≠0.
R06 : jauge locale candidate D_μΨ=(∂_μ−ie_g A_μ)Ψ, F=dA, L_g=−|DΨ|²/2−(∂T)²/2−U_R−F²/4. Pour Γ>0, C_μ=∂_μΦ−e_g A_μ, E_A^μ=∇_νF^{νμ}+e_g Γ²C^μ, E_Φ=∇_μ(Γ²C^μ), E_Φ−∇_μE_A^μ/e_g≡0. Le vecteur canonique a m_A²=e_g²v² au vide brisé, trois polarisations. Aucun photon sans masse dérivé. Champ vectoriel et terme cinétique postulés.
Graphe : U_ij=exp(iθ_ij), E_lien=1/2 Σ w_ij|Ψ_i−U_ijΨ_j|² ; invariant sous rotation conjointe des nœuds et liens. Holonomie W_C=∏_C U_ij. Frustration géométrique ≠ contradiction sémantique.

## 6. Portes de validation
G1 : 80 tests de régression R01–R06, aucun échec, skip ou expected failure ; exécuter run_foundations.py. Le manifeste des blobs identifie les 13 scripts historiques effectivement testés. G2 : cohérence des hypothèses, unités et équations ; matrice de traçabilité. G3 : registre F01–F59 conservant les réserves et recoupements. G4 : CI sur branche isolée et preuve d'exécution distante séparée. G5 : aucune modification de master par cette opération.
Limites : les tests ne remplacent pas les preuves ; pas de validation expérimentale, pas de dérivation d'Einstein, de Maxwell sans masse, de Schrödinger/Born, du spin, des fermions, de CKM/PMNS, des masses neutrinos, des courbes SPARC ou de la vérité sémantique. Ne pas transformer les résultats conditionnels en revendications empiriques.

## 7. Reproduction
Depuis la racine : python -m pip install -r research/TTC-R07/requirements.txt ; python research/TTC-R07/run_foundations.py --report regression-summary.json.
Workflow : .github/workflows/ttc-scientific-validation.yml. Les résultats distants doivent être associés au SHA du commit réellement exécuté, pas au seul nom de branche. Ne pas déclarer la CI verte sans confirmation.
