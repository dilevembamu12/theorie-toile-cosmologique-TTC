# Contrat de référence TTC v2 — obligatoire pour TTC–TET–1D

Décision du porteur de recherche, 2026-12-19 : toujours vérifier la branche research/ttc-v2 avant d'utiliser une affirmation, formule ou conclusion TTC. master et le White Paper 1.0 sont historiques. Ne pas modifier ni fusionner les branches de référence sans décision explicite.

## Procédure à chaque étape
1. Lire les sources pertinentes sur research/ttc-v2, relever leurs SHA (commit ou blobs) et les réserves applicables ; vérifier les évolutions depuis le dernier contrôle.
2. Priorité aux spécifications consolidées et aux corrections ultérieures pertinentes, en distinguant secteur canonique, extension candidate et approximation numérique. En cas de conflit, documenter et suspendre la conclusion dépendante.
3. Classer chaque proposition : héritée, dérivée conditionnellement, nouveau postulat TET, hypothèse ouverte, réfutée, ou résultat numérique limité. Aucun résultat de CI ne démontre la physique.
4. Enregistrer la matrice source / formule / statut / réserve dans chaque livraison ; actualiser HANDOVER. Si accès indisponible, le signaler et ne pas présenter une affirmation TTC comme vérifiée.
5. Numérotation TTC-TET-1D.Rxx distincte de TTC-Rxx.

## Réconciliation initiale de TTC-TET-1D.R01
Sources contrôlées sur research/ttc-v2 :
- research/TTC-R07/TTC-R-CANONICAL-SPEC.md, blob 2f09b0dba4857f3501e4c215d00879331fb8b333.
- research/TTC-R13/TTC-R-DYNAMIC-SPEC.md, blob 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c.
- research/TTC-R02/TTC-R02-GEOMETRIE-ET-TOPOLOGIE.md, blob 05792ba8991b76dd710e7a3d20e6fe416172bb85.
- research/TTC-R23/TTC-R23-CHECKPOINT-01.md, blob 1cb585de74bf3d4df2d010f93f64b05cd30e235c.
- research/TTC-R23/TTC-R23-A01-SOURCE-RECONCILIATION.md, blob 20626d1629bdb6f3ab4f99c1fe5ae71eea578b25.

| Sujet | Décision |
|---|---|
| Dimensions | Déjà corrigées par TTC v2 : [β]=E², [λ]=E. Ne pas présenter comme découverte nouvelle. |
| Potentiel | Remplacer U historique par U_R=αD²/4+βτ²/2+λτD, D=X²+Y²−v², τ=T−w ; β>0, αβ>2λ², v>0. Vide Γ=v,T=w. Les formules de minimum de R01 TET concernent uniquement U historique. |
| Champs | Utiliser u=(X,Y,T), Ψ=X+iY, Γ=|Ψ| ; Φ définie seulement pour Γ>0. |
| Vortex et winding | Déjà traités par TTC-R02 ; winding modifiable par passage à Γ=0, énergie logarithmique, pas de particule ponctuelle démontrée. Derrick exclut les solitons statiques non triviaux sous les hypothèses indiquées en 3D. |
| Causalité | TTC-R13 TH06 : caractéristiques nulles du modèle canonique ; un graphe fondamental ou une dynamique non locale est un nouveau postulat, non une conséquence TTC v2. |
| Modèle 1D | Action témoin mise à jour : S=Σ_e ∫dt ds A_e [ (|u_t|²−|u_s|²)/2−U_R(u) ], A_e>0 constant [A_e]=E⁻² si dimensions 3+1 conservées. Jonctions continues, Σ A_e∂_out u=0. Courant global O(2) et énergie conservés sous conditions appropriées. |
| Phase linéaire | Benchmark M0 reste applicable autour du vide constant Γ=v>0 ; ce n'est pas une preuve de la TTC. |
| R23 | Travaux GPP/BdG distincts du secteur canonique ; ne pas extrapoler à la matière fondamentale, à la stabilité globale ou à un filament cosmologique. Checkpoint indique R23 ouverte, R24–R37 non clôturées. |

Le document R01-FORMALISATION.md est conservé comme trace historique, avec renvoi à cette réconciliation. Audit complet des autres étapes v2 et des articles de phase/enroulement non effectué à cette date. Ne pas affirmer que l'ensemble de v2 est validé.
