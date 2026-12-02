# TTC-R04 — Spectre des masses et mélange des modes

## Périmètre et provenance
Suite de TTC-R01 à TTC-R03, en particulier TTC-R03-POTENTIEL-ET-VIDE.md (blob c76dc16206d28ff268a2593faf5be6a6cdc64bd7) et TTC-R02-GEOMETRIE-ET-TOPOLOGIE.md (blob 05792ba8991b76dd710e7a3d20e6fe416172bb85). Modèle de référence : K=Γ² et U_R, β>0, αβ>2λ², vΓ>0. Calcul classique, quadratique, autour d'un fond homogène constant en espace-temps plat; pas de gravitation dynamique, jauge, température ni corrections radiatives. Les masses sont celles des modes linéaires, pas des identifications de particules expérimentales. Les paramètres numériques sont exprimés dans une unité d'énergie commune fixée.

## 1. Expansion autour du vide
Choisir (X,Y,T)=(p,0,T0), p>0, sur le cercle stationnaire. Pour U_R, p=vΓ et T0=vT; pour MCW-1 original dans le régime brisé, p²=B/A, T0=T*(p²), notation R03. Écrire X=p+σ,Y=π,T=T0+τ. La matrice de Hess du potentiel à ce point est
$$H=\begin{pmatrix}a&0&c\\0&0&0\\c&0&b\end{pmatrix},\qquad a=2\alpha p^2,\ b=\beta,\ c=2\lambda p.$$
Les trois entrées a,b,c ont dimension E². Avec la métrique cinétique minimale I, L2=−(∂δ)²/2−δᵀHδ/2 où δ=(σ,π,τ). Au vide symétrique (X=Y=0,T=T*(0)) avec β≠0, H=diag(−B,−B,β). Les masses de X,Y sont dégénérées, pas nécessairement nulles. Au point critique B=0, une Hessienne nulle dans ces directions n'implique pas que le potentiel soit plat au-delà du second ordre (voir R03).

## 2. Diagonalisation
$$D=\sqrt{(a-b)^2+4c^2},\quad m_\pm^2=\frac{a+b\pm D}{2},\quad m_0^2=0.$$
Pour D>0, θ=atan2(2c,a−b)/2. Les vecteurs propres dans l'ordre (σ,π,τ) sont v−=(−sinθ,0,cosθ), v0=(0,1,0), v+=(cosθ,0,sinθ). Les modes sont χ_i=v_iᵀδ. Le choix des signes est conventionnel. Si D=0, toute rotation dans le bloc radial-tension est admissible : aucun angle physique unique. Si λ=0, les champs se découplent à l'ordre quadratique et leurs masses au carré sont a,b; leur ordre dépend de a−b. Le mode nul est un Goldstone scalaire de la symétrie globale U(1) brisée, pas un photon de spin 1. La brisure, la quantification et les interactions de jauge ne doivent pas être confondues.

## 3. Stabilité et dispersion
m+²+m−²=a+b et m+²m−²=ab−c²=2p²(αβ−2λ²).
Pour β>0 : produit positif implique deux masses carrées positives; produit nul implique un second mode nul; produit négatif implique exactement un mode tachyonique. Au seuil, le second mode nul est lié à la vallée dégénérée R03 et n'est pas un second Goldstone imposé par une nouvelle symétrie. Pour β≤0, pas de conclusion de stabilité globale à partir de cette formule seule; R03 exclut ce domaine du modèle de référence.
Dans Minkowski, ω_i²=k²+m_i². Si m_i²=−μ², les perturbations k<μ possèdent une branche croissante exp[t√(μ²−k²)], à k=μ les solutions sont constantes ou linéaires en t, et à k>μ elles oscillent. Pour le Goldstone homogène k=0, le modèle linéaire admet aussi une dérive linéaire en phase : ne pas confondre stabilité spectrale, convergence asymptotique et stabilité non linéaire. Le signe négatif n'est pas une preuve de propagation supraluminique. Le cône caractéristique des équations minimales reste celui de la métrique d'espace-temps.

## 4. Extension géométrique R02
K_R=Γ²(1+q(T)Γ²), q≥0. À un fond constant stationnaire sur le cercle, la métrique cartésienne au point choisi vaut G=diag(1,1+q(T0)p²,1). Le problème physique est H v=m²G v, avec v_iᵀGv_j=δij. Seule la normalisation angulaire change : χ0=√(1+q(T0)p²)π=√K_R(p,T0)δΦ à l'ordre linéaire. Les deux masses non nulles et leur mélange sont exactement ceux du modèle minimal. Pour une autre phase de vide, tourner H,G,v simultanément dans le plan X,Y. L'égalité des spectres à un fond constant ne garantit pas l'égalité des interactions, des spectres sur fonds variables ou des corrections quantiques. L'extension R02 n'est donc pas justifiée par les masses seules.

## 5. Hiérarchie et limites
ε=αβ−2λ². À p>0 fixé et trace positive non nulle, m−²=2p²ε/m+², donc m+/m−=m+²/√(2p²ε) pour ε>0. La hiérarchie devient arbitrairement grande quand ε→0⁺, mais cela ne constitue pas une prédiction des masses observées ni une protection radiative. Une autre possibilité est un secteur tension lourd β≫a, |c|, avec a−c²/β positif. Pour β grand à a,c fixés, m−²→a et m+²≈β+c²/(β−a), θ tend vers ±π/2 avec la convention choisie. Pour c petit et a≠b, le déplacement de chaque valeur propre est d'ordre c²/|a−b|. Une hiérarchie peut exister sans réglage près de la frontière, par séparation d'échelles; la naturalité quantique de ces échelles reste à établir.

## 6. Intégration du mode lourd : correction importante
Minimiser U en T donne la courbure statique a−c²/b=2p²(α−2λ²/β). Elle n'est en général pas une masse propre. Au niveau quadratique euclidien (z=k_E²), éliminer τ par son équation linéaire donne le noyau exact
$$K_{\rm eff}(z)=z+a-\frac{c^2}{z+b}.$$
Pour b>0, |z|≪b, l'expansion donne K_eff=(a−c²/b)+(1+c²/b²)z+O(c² z²/b³). La masse effective à cet ordre est (a−c²/b)/(1+c²/b²), pas seulement la courbure statique. L'approximation suppose un pôle léger, une séparation d'échelles et néglige les interactions; les pôles exacts se lisent dans det(zI+H)=(z+b)K_eff(z) pour le bloc 2×2, avec précaution si c=0 (pôle lourd découplé). La réduction du potentiel seule ne remplace pas l'élimination dynamique.

## 7. Identifiabilité
Si p est connu et les deux masses et l'angle mesurés avec une définition physique des champs, alors a=m+² cos²θ+m−² sin²θ, b=m+² sin²θ+m−² cos²θ, c=(m+²−m−²)sinθ cosθ. On en déduit α=a/(2p²), β=b, λ=c/(2p). Deux masses sans angle ne fixent pas trois entrées indépendantes. Si p n'est pas connu, d'autres dégénérescences subsistent. Ce spectre ne prédit ni le nombre de générations fermioniques, ni CKM/PMNS, ni une identification de ses modes à des particules connues. Tous les modes du modèle scalaire minimal ont spin 0 sous quantification conventionnelle; trois champs réels ne sont pas trois familles de fermions.

## 8. Vérification et limites
14 tests unittest exécutés localement; 500 matrices aléatoires confrontées à numpy.linalg.eigvalsh, 200 configurations aléatoires stables, 16 combinaisons phase et métrique, tests symboliques de Hessienne/polynôme/Schur, cas dégénérés, seuil et dispersion. Graine déterministe. Un échec initial du test symbolique provenait de deux symboles SymPy homonymes mais d'hypothèses différentes dans charpoly; corrigé en calculant le déterminant directement. Résultat final : 14/14. Les tests n'établissent pas la stabilité non linéaire, les taux de décroissance, les corrections radiatives ou l'existence de particules observées. Le calcul numérique de la racine légère utilise le produit des racines pour limiter la cancellation; le déterminant lui-même peut perdre en précision près de ε=0. Employer arithmétique exacte ou haute précision dans ce régime. Aucune CI distante exécutée à cette étape.
Reproduction : pip install -r requirements.txt ; python -m unittest -v test_spectrum.
Décision : conserver K=Γ² comme référence; K_R reste une extension candidate. Prochaine étape R05 : stabilité dynamique, énergie, perturbations, convergence numérique et distinction entre oscillation, croissance et relaxation.
