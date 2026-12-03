# TTC-R06 — Symétries, Noether et limite du secteur électromagnétique

## Périmètre et conventions
Modèle canonique R01–R05 en Minkowski, signature (-+++), c=ℏ=1; u=(X,Y,T), Ψ=X+iY, Γ²=X²+Y², phase Φ modulo 2π si Γ>0. L=−Σ∂_μu_a∂^μu_a/2−U_R. Le champ T est scalaire et réel. L'analyse est classique; une jauge éventuelle est une extension distincte.
Sources : [TTC-R05](../TTC-R05/TTC-R05-DYNAMIQUE-ET-STABILITE.md), [document Maxwell historique](../../TTC-maxwell-derivation.md) (blob historique cafcc6158e29e1014fcf4a40a64dbfc82c93ec96); D. Tong, [Classical Field Theory](https://www.damtp.cam.ac.uk/user/tong/qft.htm).

## Symétries et identités hors solution
L'action est Poincaré-invariante sur Minkowski et O(2)-invariante dans (X,Y); la composante connexe SO(2) est U(1), avec conjugaison Ψ→Ψ* comme symétrie discrète. Un vide brisé particulier n'est pas invariant sous tout U(1). Aucun décalage T→T+c ni invariance d'échelle n'est imposé. Une translation locale de phase seule modifie l'action.
Pour E_a=□u_a−U_,a, la variation δX=−εY, δY=εX donne
$$j^\mu=Y\partial^\mu X-X\partial^\mu Y=-\Gamma^2\partial^\mu\Phi,\qquad \partial_\mu j^\mu=YE_X-XE_Y.$$
La densité j⁰=X Ẏ−Y Ẋ et Q=∫j⁰ sont conservées sur solution avec flux nul ou conditions périodiques. Q est signée, sans dimension en 3+1, et n'est pas identifiée à une probabilité ou à une charge électrique.
$$\Theta^{\mu\nu}=\sum_a\partial^\mu u_a\partial^\nu u_a+g^{\mu\nu}\mathcal L,\quad \nabla_\mu\Theta^{\mu\nu}=\sum_a E_a\partial^\nu u_a.$$
Sur fond courbe fixé, utiliser □=∇_μ∇^μ. Pour E_a=0 la divergence covariante s'annule. En Minkowski, P^ν=∫Θ^{0ν} et M^{ρσ}=∫(x^ρΘ^{0σ}−x^σΘ^{0ρ}) sont conservés sous conditions de frontière appropriées. Sur espace courbe, une énergie globale conservée ne suit pas de la divergence seule; un champ de Killing k donne ∇_μ(Θ^{μν}k_ν)=0. Ce n'est pas une dérivation de la gravitation.

## Audit du secteur de jauge
Le document historique postule la promotion locale et ajoute un champ indépendant A_μ et son terme de Maxwell; cette extension n'est pas déduite du modèle minimal. Avec g≠0 (couplage, à distinguer de la métrique), C_μ=∂_μΦ−gA_μ, F_μν=∂_μA_ν−∂_νA_μ, Φ→Φ+χ, A_μ→A_μ+∂_μχ/g, C et F invariants. En cartésiennes, D_μΨ=(∂_μ−igA_μ)Ψ évite la singularité polaire.
$$\mathcal L_g=-\tfrac12|D\Psi|^2-\tfrac12(\partial T)^2-U_R-\tfrac14F_{\mu\nu}F^{\mu\nu}.$$
Le terme de jauge canonique est un choix supplémentaire; l'invariance permet d'autres interactions. Avec J^μ=−Γ²C^μ, E_Φ=∇_μ(Γ²C^μ), E_A^μ=∇_νF^{νμ}+gΓ²C^μ. L'équation correcte est ∇_νF^{νμ}=gJ^μ=−gΓ²C^μ, contrairement au signe de la section 6.2 historique. L'identité de Bianchi ∇_[μF_νρ]=0 suit de F=dA. La seconde identité de Noether est E_Φ−∇_μE_A^μ/g≡0 (localement où la carte polaire est valide). Ce sont des identités classiques, pas des identités de Ward-Takahashi quantiques prouvées.
Au fond Γ=p>0, T=T0, C=F=0, la jauge unitaire locale donne −g²p²A_μA^μ/2. Le spectre linéaire contient un vecteur massif de trois polarisations, m_A²=g²p²; si le terme cinétique est −ZF²/4 avec Z>0 constant au vide, m_A²=g²p²/Z. La phase devient la polarisation longitudinale. Le nombre de degrés physiques est cinq (2 scalaires + 3 vectoriels), contre trois scalaires + deux vectoriels libres avant couplage. L'invariance de jauge est compatible avec la masse, qui ne peut pas être supprimée par choix de jauge. La jauge unitaire n'est pas une carte globale au travers des zéros de Ψ.
Un photon non massif requiert par exemple un vide chargé nul stable, un secteur découplé ou une nouvelle symétrie de jauge non brisée; aucun n'est adopté dans la référence actuelle. Une charge électrique mesurée n'est pas dérivée de g. Le secteur jaugé est seulement candidat.

## Graphe KontEx : invariances structurelles
Pour liens U_ij=e^{iθ_ij}, U_ji=U_ij*, énergie E=Σ w_ij|Ψ_i−U_ijΨ_j|²/2 (une fois par arête), la transformation conjointe Ψ_i→e^{iχ_i}Ψ_i, U_ij→e^{iχ_i}U_ije^{-iχ_j} conserve E. Elle ne s'applique pas en gardant les liens fixes. W_C=∏_C U_ij est invariant pour un cycle orienté; 1−Re W_C quantifie une frustration géométrique. Pour amplitudes non nulles et liens imposés, W_C≠1 empêche de satisfaire simultanément toutes les égalités Ψ_i=U_ijΨ_j du cycle. L'holonomie seule ne prouve aucune contradiction sémantique. Le modèle sans sources possède toujours le problème des minima uniformes de R05; l'encodage des relations et les sources indépendantes de vérité restent à construire.

## Validation
15 tests R06, dont identités symboliques génériques en 1+1, identité de Bianchi et exemple de Lorentz en 3+1, charge locale discrète et invariances de graphe. Les preuves analytiques sont écrites pour 3+1; les tests de plus basse dimension ne sont pas une preuve exhaustive de toutes les identités en 4D. Les imports de R05 supposent la structure de dossiers research/TTC-R05 et research/TTC-R06. Reproduire avec python -m unittest -v test_symmetries dans ce dossier; voir test-results.txt. Réexécution globale via R07. Aucune conclusion sur la QED expérimentale ou les fermions.
