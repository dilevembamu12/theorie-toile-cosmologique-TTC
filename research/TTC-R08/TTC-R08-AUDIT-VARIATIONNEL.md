# TTC-R08 — Audit variationnel covariant
Référence : TTC-R07/TTC-R-CANONICAL-SPEC.md, version 0.1.0-research. Métrique lorentzienne fixée, suffisamment régulière, signature (-+++). Aucun calcul d'Einstein ni variation gravitationnelle à cette étape.
## Action et frontière
S=∫ sqrt(-g)[−g^{μν}Σ_a ∂_μu_a ∂_νu_a/2−U_R]d⁴x, u=(X,Y,T).
δS=∫ sqrt(-g) Σ_a (□_g u_a−U_,a)η_a d⁴x−∫_∂M Σ_a η_a∇^μu_a dΣ_μ.
□_g f=(sqrt(-g))⁻¹∂_μ(sqrt(-g)g^{μν}∂_νf).
Le terme de frontière utilise l'élément orienté dΣ_μ. Sur une frontière non nulle avec normale unitaire n, dΣ_μ=ε n_μ dΣ, ε=n·n. Sur une frontière temporelle (normale spatiale), le terme B=−∫ κ(u−f)²/2 dΣ donne n·∇u+κ(u−f)=0 ; sur une frontière d'autre signature adapter ε. Dirichlet : η=0 ; Neumann homogène : flux normal nul ; périodique : contributions opposées annulées. Les surfaces nulles nécessitent un traitement spécifique. Conditions variationnelles ne garantissent pas à elles seules un problème de Cauchy bien posé.
## Équations
D=X²+Y²−v², τ=T−w.
E_X=□_g X−X(αD+2λτ), E_Y=□_g Y−Y(αD+2λτ), E_T=□_g T−βτ−λD.
En carte polaire Γ>0, E_Γ=cosΦ E_X+sinΦ E_Y, E_Φ=Γ(−sinΦ E_X+cosΦ E_Y). Le jacobien dégénère à Γ=0 : conserver les coordonnées cartésiennes.
Extension candidate L_phase=−K(Γ,T)(∂Φ)²/2 : E_Γ=□Γ−K_,Γ(∂Φ)²/2−U_,Γ ; E_Φ=∇_μ(K∇^μΦ) ; E_T=□T−K_,T(∂Φ)²/2−U_,T. Les trois équations proviennent de la même action. Pour MCW-2 K=Γ²+γT, le coefficient de phase est K et non Γ², et K_,T=γ. Cette extension reste rejetée globalement sur T réel pour γ≠0 (R02).
## Seconde variation
δ²S[η,ζ]=−∫sqrt(-g)[Σ ∇η·∇ζ+ηᵀ H_U ζ]d⁴x, pour variations de support compact ou frontières compatibles. Le Jacobi est □_g I−H_U. La signature lorentzienne rend la seconde variation indéfinie en général ; stationnarité de l'action n'est pas minimisation de l'énergie.
## Conservation et FLRW imposé
Θ^μ_ν=Σ∂^μu_a∂_νu_a+δ^μ_ν L ; ∇_μ Θ^μ_ν=Σ E_a∂_νu_a.
Sur ds²=−dt²+a(t)²dx², □_g=−∂_t²−3H∂_t+a⁻²Δ. Pour champs homogènes, ρ=Σu̇²/2+U_R, P=Σu̇²/2−U_R, ρ̇=−3HΣu̇² ; Q_c=a³(XẎ−YẊ) constant par volume comobile unitaire.
Simulation : a=exp(Ht), H∈{−0.1,0,0.1}, α=1.5, β=1, λ=0.5, v=1,w=0. u(0)=(1.1,0.1,0.08), u̇(0)=(0.02,0.2,−0.03), intervalle [0,5]. DOP853 rtol=1e−11, atol=1e−13. ρ0=0.0508 ; ρ5=0.5561877077,0.0508,0.00715666353 respectivement. Erreurs absolues maximales du bilan intégré 4.034e−12 et de la charge 9.988e−13. Pas de prédiction d'expansion : H est imposé, paramètres adimensionnés arbitraires. Les identités sont génériques en 4D ; certains tests symboliques utilisent 1+1.
## Validation
14 tests locaux réussis, réexécutés avec les blobs distants 620c8c573638809173b44c90ea3b68822c8b7db6 (source) et f88be81a32b3a4ffb5aa6c53d607deb248804d14 (tests), durée 3.490 s lors de la reprise. Les preuves originales sont conservées. Reproduction : python -m unittest -v test_variation. Les géométries coordonnées sphériques et Rindler sont des cartes de Minkowski, non des preuves de courbure intrinsèque. Le fond FLRW n'est pas dynamique. La CI R07 a réussi 80/80 sur le commit ca7960c69cfe83d1ddf8b31e8dfaa547a060c6ef, run 47006220092. R08 requiert une nouvelle CI incluant ses 14 tests.
