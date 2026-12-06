# TTC-TIC-R01.B — Matrice de différenciation scientifique
Date: 2026-12-06. Statut: revue ciblée initiale, non systématique; originalité non démontrée.
Filiation TTC-R: checkpoint 48a904a6326585eec9eceb72c87c6761673c8ebb. La validité physique de TTC-R et la validité informatique de TTC-TIC sont indépendantes. KONTeX V3 (Keep Context Anywhere) est le laboratoire d'application.

## Antériorités vérifiées (notices et résumés, non lecture intégrale)
| ID | Référence | Acquis à ne pas revendiquer | Question TTC-TIC |
|---|---|---|---|
| A01 | McCarthy 1993 https://ijcai.org/proceedings/1993/78 | contexte comme objet logique | dynamique quantitative |
| A02 | AGM 1985, synthèse https://plato.stanford.edu/archives/spr2025/entries/logic-belief-revision/ | révision des croyances | tensions pondérées et révision autorisée |
| A03 | https://plato.stanford.edu/archives/sum2024/entries/dynamic-epistemic/ | changements de croyances multi-agents | couplage avec actions contrôlées |
| A04 | Brewka Eiter 2007 https://aiinternational.org/Library/AAAI/2007/aaai07-060.php | équilibres multicontextuels | régulation quantitative |
| A05 | Brewka et al 2018 https://doi.org/10.1016/j.artint.2017.11.007 | systèmes réactifs hétérogènes | optimisation sous contrats |
| A06 | Shuman et al 2013 https://doi.org/10.1109/MSP.2012.2235192 | traitement spectral sur graphes | propagation contextualisée |
| A07 | Arenas et al 2008 https://doi.org/10.1016/j.physrep.2008.09.002 | synchronisation et stabilité | rôle utile de phase, non imposé |
| A08 | Hansen Ghrist 2019 https://doi.org/10.1007/s41468-019-00038-7 | laplacien de faisceau | couplage contextuel |
| A09 | Hansen Ghrist 2021 https://doi.org/10.1137/20M1341088 | diffusion entre espaces d'opinions | contraintes d'autorité et preuves |
| A10 | Friston 2010 https://doi.org/10.1038/nrn2787 | énergie libre et adaptation | comparaison des objectifs, sans équivalence physique |
| A11 | Mei et al 2025 https://arxiv.org/abs/2507.13334 | context engineering | bénéfice mesurable d'un modèle dynamique |
| A12 | Li et al 2026 https://arxiv.org/abs/2602.05892 | ContextBench, récupération | évaluation de pertinence et coût |
| A13 | Sternberg 1984 https://doi.org/10.1017/S0140525X00044629 | dimension contextuelle de l'intelligence | distinguer intelligence humaine et informatique |
| A14 | Khanna 2014 https://hbr.org/2014/09/contextual-intelligence | terme intelligence contextuelle | définition opérationnelle informatique |
| A15 | W3C 2013 https://www.w3.org/TR/prov-o/ | provenance | preuves liées au contrat |
| A16 | Ames et al 2019 https://arxiv.org/abs/1903.11199 | contrôle sous contraintes de sûreté | séparation contrôle et optimisation |

## Candidat formel de référence (non original)
G=(V,E), espaces euclidiens locaux X_i, espaces comparables Y_e, applications linéaires A_ie et A_je. D x sur e = A_ie x_i - A_je x_j. T_e=||D_e x||²; W diagonale par blocs positive; E(x)=1/2 ||W^(1/2) D x||². Gradient D^T W D x. Pour W,D fixes, x'=-D^T W D x implique E'=-||grad E||². Cette décroissance ne prouve ni vérité ni intelligence. Exemple: consensus erroné, poids nuls, applications non injectives. Fixer les références autorisées et distinguer absence de preuve de contradiction. Une contrainte KCC n'est jamais une pénalité échangeable contre un gain de score.
La phase doit correspondre à un phénomène cyclique observable; pas d'encodage angulaire arbitraire des versions Git. Synchronisation n'implique ni vérité ni conformité. Une dynamique discrète/hybride est une alternative légitime.

## Hypothèses et falsification
H01: la diffusion hétérogène apporte un gain face à la recherche hybride et au graphe classique. Comparer au laplacien de faisceau sans couplage nouveau.
H02: le couplage tension-phase-cohérence améliore la coordination sur des processus réellement cycliques. Ablation sans phase, mêmes budgets, traces et tâches; rejeter si pas de gain robuste.
H03: les contraintes et preuves diminuent les violations sans surcoût prohibitif. Comparer au moteur de règles déterministe avec mêmes permissions.
H04: le modèle augmente la réussite fonctionnelle ou réduit le coût par tâche acceptée. ContextBench pour récupération; scénarios distincts pour collaboration, contrats et reprise.
Mesures: précision/rappel/F1, réussite, tokens, coût, latence, violations et faux blocages. Préenregistrer seuils, graines, jeux de test et analyse statistique avant expériences. Comparaisons à budget égal; éviter fuite des annotations gold. Aucune expérience exécutée.

## Réserves et suite
- Revue ciblée, pas de recherche bibliographique systématique ni preuve de nouveauté; étendre notamment systèmes distribués, logiques paraconsistantes, optimisation et contrôle.
- Consulter les textes intégraux et établir les équivalences formelles avant toute revendication.
- R01 demeure ouverte; prochaine opération TTC-TIC-R01.C: protocole de revue systématique, recherche de travaux concurrents et registre des hypothèses falsifiables.
- Pas de modification de master ni de research/ttc-v2; aucun calcul cosmologique nouveau.
