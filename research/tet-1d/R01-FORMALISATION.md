# R01 — Formalisation du filament TTC–TET–1D

Date : 2026-12-19. Statut : dérivations conditionnelles et benchmark numérique analytique, pas une validation physique.

## Audit du cadre parent
Source : TTC-White-Paper.md, blob ecd03fe66756a6d271070c68917687c8eeec6e9b, §1.2, 2.1–2.6, 4.4–4.5.
MCW-1 est une théorie de trois champs scalaires sur un espace-temps 3+1. La topologie de graphe fondamentale, le mécanisme de dénouement et l'interface d'adressage n'en découlent pas. §4.5 exclut explicitement la signalisation supraluminique par intrication.
En unités naturelles 3+1, [Γ]=[T]=E, [Φ]=1 et [U]=E⁴ imposent [α]=1, [β]=E², [λ]=E (contrairement aux dimensions indiquées dans §2.1).
Le minimum homogène pour Γ₀≠0 satisfait α(Γ₀²−vΓ²)+2λT₀=0 et β(T₀−vT)+λΓ₀²=0. En particulier T₀=vT−λΓ₀²/β et Γ₀²=(αvΓ²−2λvT)/(α−2λ²/β), si β>0 et le dénominateur est non nul. Les valeurs vΓ,vT ne sont généralement pas le minimum couplé. Conditions suffisantes de stabilité du minimum non nul : β>0, α>2λ²/β, Γ₀²>0. Hessienne : [[2αΓ₀²,2λΓ₀],[2λΓ₀,β]]. Aucune modification du white paper parent.

## Deux voies
A : filament émergent dans MCW-1. Si Φ est une phase compacte et Γ₀>0, définir Ψ=Γ exp(iΦ). Alors |∂Ψ|²=(∂Γ)²+Γ²(∂Φ)². Un ansatz de vortex rectiligne est Ψ=f(r)exp(inθ), T=T(r), f(0)=0 pour n≠0, f(∞)=Γ₀. Le nombre d'enroulement n=(1/2π)∮dΦ est entier. L'énergie par longueur du gradient de phase croît comme πΓ₀²n² ln(R/r_c) ; un cutoff ou autre mécanisme est nécessaire. Ce vortex éventuel est un défaut dans 3D, pas un substrat fondamental. Son cœur Γ=0 est même distinct de l'interprétation de la matière comme Γ élevé. Ni stabilité de matière ni dénouement réversible démontrés.
B : filament fondamental, postulat nouveau. Graphe métrique G=(V,E), chaque arête e porte un intervalle [0,L_e], temps t et champs Γ_e,Φ_e,T_e. Une application d'observation X:G→espace émergent est à construire ; aucune loi d'émergence 3D n'est donnée. Si X est une immersion euclidienne préservant la longueur, d_G≥distance euclidienne ; un raccourci requiert une autre relation géométrique et une justification physique.

## Action effective témoin
En c=ℏ=1, conserver les unités 3+1 des champs et introduire A_e>0 de dimension E⁻², paramètre de réduction effective (pas forcément une section réelle). S=Σ_e ∫dt ds A_e [½(Γ_t²−Γ_s²)+½Γ²(Φ_t²−Φ_s²)+½(T_t²−T_s²)−(U−U₀)]. S est sans dimension. A_e constant par arête. Ce modèle est une réduction / extension postulée, non une dérivation de l'espace.
Énergie H=Σ_e∫ds A_e [½(Γ_t²+Γ_s²)+½Γ²(Φ_t²+Φ_s²)+½(T_t²+T_s²)+U−U₀].
Courant de phase : ∂t(A_eΓ²Φ_t)−∂s(A_eΓ²Φ_s)=0. Aux sommets, imposer continuité et Σ flux sortants=0 pour chaque champ, avec flux A_e∂_outΓ, A_eΓ²∂_outΦ, A_e∂_outT. Conditions périodiques ou bords sans flux. La conservation du courant de phase n'est pas la preuve d'une conservation de toute l'identité matérielle.

## Régime linéaire local
Autour de Γ₀>0, T₀ constants, Φ₀ constant, la perturbation de phase φ satisfait φ_tt−φ_ss=0 sur une arête. Sur un anneau L, φ_n∝exp(i2πns/L), modes globaux. Un état global n'implique pas un accès local à une information arbitraire. Avec données initiales compactes, le front est causal. Sur le graphe local, la distance intrinsèque minimale borne la propagation.
Règle de décision : modèle local M0, état global préparé M1 (même dynamique), extension métrique M2 (nouveau postulat), non-localité dynamique M3 (nouveau postulat). Ne pas confondre ces modèles.

## Benchmark exécuté
phase_benchmark.py : anneau en unités c=1, K=AΓ₀²=1, solution exacte φ_b(s,t)=b f(wrap(s−t,L)), b=±1, f(z)=(1−z²)³ pour |z|<1, 0 sinon. Données initiales de support |s|<1, détecteur s=L/2. Énergie intégrée par quadrature du point milieu, pas 0,025. Temps de front (infimum) L/2−1.
| L | B | front | contraste avant/au front | contraste au centre | énergie | dérive relative max |
|---|---|---|---|---|---|---|
|20|10|9|0|2|2.659740255|3.29e-9|
|40|20|19|0|2|2.659740255|3.29e-9|
|80|40|39|0|2|2.659740255|3.29e-9|
PASS sur les trois longueurs. Contrôle numérique de la solution exacte, pas un solveur des champs couplés. La durée varie avec la distance. Ce test n'invalide pas H07 pour une autre dynamique ; il exclut sa déduction du seul caractère 1D dans M0. Pas d'expérience de laboratoire ni de preuve de la TTC.

## Sources externes
- Kostrykin, Potthoff, Schrader (2012), Finite propagation speed for solutions of the wave equation on metric graphs, doi:10.1016/j.jfa.2012.06.005.
- Bekenstein (1992), Chiral cosmic strings, doi:10.1103/PhysRevD.45.2794.
Les deux articles du blog Dileve sur l'enroulement résonant et l'invariant cinématique n'étaient pas accessibles lors de cette étape ; leur audit détaillé reste ouvert.

## Suite
R02 : archéologie TET et inventaire des méthodes de transduction, puis R03 : établir une configuration localisée stable et distinguer enroulement topologique et confinement de cohérence. Définir observables et mécanisme d'interaction avant toute prétention de relocalisation.

## Rectificatif de référence (2026-12-19)
Ce document initial se fondait sur master. Les corrections dimensionnelles, de vide et de topologie sont déjà traitées dans research/ttc-v2. Pour toute réutilisation, appliquer [REFERENCE-TTC-V2.md](REFERENCE-TTC-V2.md), notamment le potentiel U_R et la causalité canonique. Le benchmark linéaire reste un témoin local. Les chiffres d'exécution précédemment consignés doivent être reproduits avant certification ; aucune preuve d'exécution CI n'est jointe.
