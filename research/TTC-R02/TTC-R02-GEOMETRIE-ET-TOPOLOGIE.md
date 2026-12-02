# TTC-R02 — Géométrie interne et topologie de la Toile

Statut : résultats analytiques et tests symboliques du secteur géométrique, pas validation physique. Suite de TTC-R01. Référence historique : TTC-White-Paper.md §4 (blob ecd03fe66756a6d271070c68917687c8eeec6e9b), branche master. Le modèle de référence R01 reste intact.

## 1. Postulats et espace des champs
Hypothèse explicite R01 : Γ ≥ 0, Φ ∈ R/(2πZ), T ∈ R. La phase est une coordonnée angulaire; à Γ=0 toutes les valeurs de Φ sont identifiées. X=Γ cosΦ, Y=Γ sinΦ, Ψ=X+iY. Le véritable espace cible est R²×R, à trois degrés de liberté réels. Si Φ était réelle non compactifiée, la quantification de circulation ne suivrait pas. Une identification supplémentaire (Ψ→−Ψ) changerait la théorie.

Métrique interne (distincte de la métrique de l'espace-temps) :
$$ds_{\mathcal W}^2=d\Gamma^2+K(\Gamma,T)d\Phi^2+dT^2.$$
K a dimension E². Les tests Python utilisent des variables adimensionnées par une échelle d'énergie fixe. Les formules dimensionnelles ci-dessous rétablissent M.

## 2. Référence minimale régulière
Pour K=Γ², dΓ²+Γ²dΦ²=dX²+dY². La métrique cible est plate. La dégénérescence polaire à Γ=0 est purement coordonnée. Le potentiel R01 est un polynôme lisse en X²+Y² et T; sous β>0, αβ>2λ², vΓ>0, ses minima forment un cercle Γ=vΓ,T=vT. Le secteur cinétique est positif en coordonnées cartésiennes.

## 3. Nouvelle faille : candidat exponentiel précédent
Soit K=Γ²exp[ξ(T−vT)/M], M>0, b=ξ/(2M) et f=√K=Γ exp[b(T−vT)].
Pour Γ>0, dans une base orthonormée, les composantes non triviales de Riemann (convention de courbure usuelle) sont R_{aφcφ}=−f_{,ac}/f, a,c∈{Γ,T}. La base (Γ,T) est plate. Donc
$$H_f/f=\begin{pmatrix}0&b/\Gamma\\ b/\Gamma&b^2\end{pmatrix},\qquad R_{\mathcal W}=-2b^2.$$
L'invariant quadratique de Riemann vaut
$$\mathcal I=4(b^4+2b^2/\Gamma^2).$$
Il diverge lorsque Γ→0 si b≠0, même si la courbure scalaire est constante. Le rapport circonférence/rayon tend vers 2πexp[b(T−vT)], et non 2π en général. La singularité ne peut pas être supprimée par le seul passage en cartésiennes. Ce candidat doit être rejeté comme modèle global incluant Γ=0, sauf b=0. Il reste une carte locale sur Γ>0, à étudier séparément.

MCW-2 linéaire K=Γ²+γT n'est pas globalement positif sur le domaine T∈R si γ≠0 et ne permet pas en général de contracter le cercle à l'origine. L'absence de fantômes cinétiques n'est pas garantie. Une restriction de domaine modifierait les hypothèses.

## 4. Candidat géométrique régulier
Proposition nouvelle, non équivalente à MCW-2 :
$$q(T)=\frac{\kappa}{M^2}\exp[\xi(T-v_T)/M],\quad K_R=\Gamma^2(1+q(T)\Gamma^2),\quad M>0,\ \kappa\ge0.$$
κ, ξ sont sans dimension. K_R a dimension E². En cartésiennes :
$$ds^2=dX^2+dY^2+dT^2+q(T)(X\,dY-Y\,dX)^2.$$
Le tenseur métrique est I+q aaᵀ avec a=(−Y,X,0). Ses valeurs propres sont 1,1,1+q(X²+Y²), son déterminant est 1+q(X²+Y²). Il est lisse et strictement positif en tout point fini, y compris Γ=0. Le rapport circonférence/rayon tend vers 2π. Le modèle minimal est récupéré pour κ=0. Pour ξ≠0 et κ>0, le couplage phase-tension est non trivial. La normalisation et les paramètres restent à déterminer empiriquement.

Pour f=Γ√(1+qΓ²), lim_{Γ→0} f_{,ΓΓ}/f=3q, lim f_{,ΓT}/f=lim f_{,TT}/f=0. Ainsi, sur l'axe, R=−6q et I=36q², finis pour T fini. La positivité de la métrique est une propriété cinétique locale et non une preuve de stabilité dynamique globale, de renormalisabilité ou de validité expérimentale. K_R définit une interaction dérivative effective; l'échelle de coupure doit être étudiée.

## 5. Topologie et limites
L'espace cible complet est contractile (π_n=0 pour n≥1). La variété du vide est S¹ pour le potentiel R01 et Γ≥0. π₁(S¹)=Z; π₂(S¹)=π₃(S¹)=0. Une boucle fermée où Ψ≠0 possède un entier de winding n=(1/2π)∮dΦ. Toute boucle contractile dans la région Ψ≠0 a n=0. Le winding peut changer si le champ traverse zéro ou si les conditions aux limites changent. L'intégrale de différences pondérées arbitrairement sur un graphe n'est pas cet invariant.
Dans 3 dimensions spatiales, les défauts globaux associés à π₁ sont des lignes/vortex; pour un vortex global isolé de winding n dans un vide à K_v>0, l'énergie par unité de longueur extérieure croît comme π K_v n² log(R/r_core), sous les hypothèses asymptotiques usuelles. Ce n'est pas une particule ponctuelle de masse finie. Le simple demi-tour Φ→Φ+π donne Ψ→−Ψ et n'est pas un winding fermé du champ scalaire monovalué. Le spin 1/2, la statistique fermionique et Pauli ne sont donc pas déduits de cette topologie. Des structures supplémentaires devraient être justifiées.

## 6. Obstruction de Derrick
En espace plat 3D, pour une configuration statique lisse, énergie finie, gradients du second ordre (énergie quadratique en premières dérivées), potentiel R01 non négatif et conditions de vide à l'infini, dilater x→x/a donne E(a)=a E_grad+a³ E_pot. La stationnarité à a=1 impose E_grad+3E_pot=0, impossible pour une configuration non triviale. Cela exclut les solitons ponctuels statiques de ce type, pas les solutions dépendant du temps, gravitationnelles, jaugées ou à dérivées supérieures. La TTC ne peut pas assimiler un défaut statique quelconque à une particule stable.

## 7. Audit de l'interprétation quantique
La conservation relativiste du courant de phase porte sur Γ²∂^μΦ (ou K∂^μΦ), pas directement sur une densité de probabilité positive Γ². Une limite non relativiste doit être dérivée autour d'un état précis. En unités naturelles, la décomposition de Schrödinger pour ψ=A exp(iΦ), A>0, impose non seulement la continuité, mais
$$-\partial_t\Phi=\frac{|\nabla\Phi|^2}{2m}+V-\frac{\nabla^2 A}{2mA}.$$
Le dernier terme (potentiel quantique) manque dans le raisonnement du White Paper §4.2. Une équation de Hamilton-Jacobi classique plus continuité ne suffit pas. En outre Γ² a dimension E², alors qu'une densité de probabilité normalisée en 3D a dimension E³; il faut justifier un facteur de normalisation et une interprétation de Born. Ces points restent ouverts pour les étapes quantiques.

## 8. Décision de conception et preuve
Référence obligatoire des prochaines analyses : K=Γ², U_R de R01. K_R est une extension candidate distincte, à comparer au modèle minimal; ne pas introduire un paramètre supplémentaire sans mesure de son apport. Les tests ci-joints vérifient les invariants, la régularité, le pullback cartésien/polaire, la positivité, des windings discrets et la relation de Derrick. Les identités sont testées symboliquement, les windings par exemples numériques. Une discrétisation polygonale n'infère pas le winding d'un chemin sous-échantillonné. Aucune simulation cosmologique, particulaire ou de détection d'hallucination ne découle encore de ces tests.

Reproduction : pip install -r requirements.txt ; python -m unittest -v test_geometry. Voir test-results.txt. Le registre R02 complète, sans écraser, R01.
