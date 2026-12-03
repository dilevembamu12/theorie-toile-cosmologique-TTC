# TTC-R v0.2.0-research — Spécification dynamique de référence
Succède à [v0.1.0](../TTC-R07/TTC-R-CANONICAL-SPEC.md), dont P01–P06 et EQ01–EQ09 restent applicables. Métrique prescrite lorentzienne 4D (-+++), c=ℏ=1. Aucun secteur gravitationnel dynamique adopté. Référence testée R01–R12 : e27038a476182c35014a59079a752284c368a5ff. Les résultats classiques conditionnels ne sont pas une validation empirique.

## Modèle canonique
u=(X,Y,T), Γ²=X²+Y², Φ=arg(X+iY) seulement si Γ>0. D=Γ²−v², τ=T−w, A=α−2λ²/β. Domaine : β>0, A>0, v>0.
L=−g^μν Σ_a ∂_μu_a∂_νu_a/2−U ; U=β(τ+λD/β)²/2+AD²/4. Vide S¹, U=0, deux modes massifs et un Goldstone scalaire. Dimensions en énergie : u,v,w,λ : E ; β : E² ; α,A,Φ : 1 ; U,L : E⁴. Ne pas assimiler le potentiel historique à U à paramètres fixés.

## EQ10 — Variation covariante (R08)
E_a=□_g u_a−U_,a ; □_g f=1/√(-g) ∂_μ(√(-g)g^μν∂_ν f).
δS=∫√(-g) E_a η_a−∫_∂M η_a ∇^μu_a dΣ_μ. Dirichlet, Neumann ou Robin avec terme de bord approprié ; frontière nulle à traiter séparément. Seconde variation : −∫√(-g)(∇η·∇ζ+ηᵀH_U ζ). Stationnarité, non minimisation. Coordonnées cartésiennes obligatoires à Γ=0.
## EQ11 — Hamiltonien ADM (R09)
ds²=−N²dt²+h_ij(dx^i+B^idt)(dx^j+B^jdt), N>0, h_ij positive. π_a=√h/N(u̇_a−B^i∂_iu_a).
H_c=N[Σπ²/(2√h)+√h h^ij Σ∂_iu∂_ju/2+√h U]+B^iΣπ∂_iu.
u̇=Nπ/√h+B^i∂_iu ; π̇=∂_i(N√h h^ij∂_ju+B^iπ)−N√h U_,u.
H_c≥0 pour |B|_h≤N ; énergie normale positive indépendamment du shift. H_c non nécessairement conservé sur fond dépendant du temps. Les contraintes gravitationnelles ne sont pas incluses.
## TH06 — Cauchy et causalité
Symbole principal g^μν ξ_μξ_ν I_3 ; caractéristiques nulles. Réduction p=n·∂u,d_i=∂_iu, symétriseur diag(1,h^ij), sous contraintes de gradient. Existence/unicité locale sous régularité et hypothèses géométriques usuelles (données H^s×H^(s−1), s>5/2 en 3D, coefficients suffisamment réguliers et bornes locales appropriées). La géométrie globalement hyperbolique ne garantit pas l'existence non linéaire globale ; frontières temporelles à traiter séparément. Causalité continue ≠ domaine de dépendance discret.
## EQ12 — Énergie relativiste (R10)
Θ_μν=Σ∂_μu∂_νu−g_μν[Σ(∂u)²/2+U]. ∇_μΘ^μ_ν=ΣE_a∂_νu_a. Trace renversée = Σ∂_μu∂_νu+g_μν U.
K=Σp²/2, G_grad=Σ|d|²/2, ρ=K+G_grad+U, P_moy=K−G_grad/3−U ; |S|≤2√(KG_grad)≤ρ. NEC/WEC/DEC satisfaites dans le domaine canonique ; SEC exige Σ(n·∂u)²≥U pour tout observateur temporel, peut être violée.
Sous Einstein minimal seulement, source faible statique R00≈ΔΨ_g=4πG_N(ρ+ΣP_i), avec ρ+ΣP_i=4K−2U. Les gradients statiques s'annulent dans cette combinaison locale ; pas de conclusion directe sur masse ADM ou lentillage.
## EQ13 — FLRW fixé (R08/R10)
ü+3Hu̇−a^−2Δu+∇U=0, H=ȧ/a. Homogène : ρ=K+U, P=K−U, ρ̇=−6HK, Q_c=a³(XẎ−YẊ) constant. w_eos=(K−U)/(K+U) si ρ>0. Sous RG et dominance de ce secteur, accélération si U>2K. Vide stable U=0 ; point symétrique positif instable. Aucune expansion prédite sur fond imposé.
## EQ14 / TH07 — Statique sphérique (R11)
Γ''+2Γ'/r−ΓΦ'^2−U_,Γ=0 ; (r²Γ²Φ')'=0 ; T''+2T'/r−U_,T=0. C_rad=r²Γ²Φ' constant, nul pour courant borné au centre sans source. Γ=B_rad/r exact incompatible avec les équations stables sans source : résidu de tension contient −αB_rad²/(λr⁴) si λ≠0 ; λ=0 échoue aussi. Γ→0 incompatible avec vide non nul et énergie finie. Derrick : E_grad+3E_pot=0 exclut les configurations statiques régulières non triviales d'énergie finie sur R³ plate sans source, sous dilatation admissible. Modes massifs extérieurs linéarisés ∼exp(−mr)/r.
## Extensions NON adoptées
C01 (R02) : K_phase=Γ²(1+q(T)Γ²), q≥0 régulier. C02 (R06) : jauge indépendante avec F², vecteur massif au vide brisé. C03 (R11) : U_J=U−Jτ, [J]=E³, source prescrite ; viriel E_grad+3E_pot+∫J x·∇τ=0 si frontières négligeables.
C04 (R12) : S_m[ψ,𝒜²g], ln𝒜=c_ΓD/(2M²)+c_Tτ/M, M>0. b_a=∂_a ln𝒜, [b_a]=E⁻¹. 𝒯_m=g_μνΘ_m^μν. E_a=−b_a𝒯_m ; ∇Θ_m=𝒯_m∇ln𝒜, ∇Θ_R=−𝒯_m∇ln𝒜 ; conservation totale sur solution. Pour poussière E_a=b_aρ_m, J=−b_Tρ_m dans la limite prescrite. Force test −∇ln𝒜 ; géodésiques nulles non paramétrées invariantes. Potentiels faibles : Ψ̃=Ψ_g+ln𝒜, Φ̃=Φ_g−ln𝒜. Force universelle linéaire ponctuelle / Newton = Σ b_i²(1+m_i r)e^(−m_i r)/(4πG_N). Aucun plateau asymptotique pour masses positives ; aucun lentillage conforme direct supplémentaire. Rétroaction métrique ouverte.
C05 (KontEx) : énergie et relaxation sur graphe, holonomie ; temps algorithmique distinct ; aucune vérité sémantique dérivée.
## Notation et limites
B^i=shift ADM, B_rad=amplitude radiale, C_rad=flux ; A=quartique réduit, 𝒜=facteur conforme, A_μ=jauge. h=det h_ij en ADM, distinct de h dans le potentiel unifié R03. w=v_T, w_eos=pression/densité. G_grad distinct de G_N. Θ=tensor, 𝒯_m=trace matière, température ϑ. Les dimensions des composantes métriques dépendent des coordonnées. Aucun calcul de masse de particule observée, de gravité émergente, de SPARC, de cosmologie auto-cohérente ou de détection sémantique validé. Voir REGISTER.md, TRACEABILITY.md, GRAVITY-GATES.md.
