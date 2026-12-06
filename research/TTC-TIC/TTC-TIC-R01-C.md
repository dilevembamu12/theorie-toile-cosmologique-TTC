# TTC-TIC-R01.C — Protocole de revue et registre expérimental
Date: 2026-12-06. Version 0.1. Protocole prospectif interne; revue systématique non exécutée. Parent: TTC-TIC-R01-B.md (5571295d55d2cfd7f9987707946a2dc3bb185cb9). TTC-R23 reste suspendue.
## Questions
RQ1: quels modèles quantifient les incompatibilités entre contextes hétérogènes?
RQ2: quand une phase observable améliore-t-elle la coordination par rapport à un ordre causal ou un automate?
RQ3: quelles méthodes garantissent les invariants sous concurrence?
RQ4: quelle contribution mesurable apporte le couplage tension-phase-cohérence au-delà des références classiques?
## Recherche reproductible
Sources prévues: OpenAlex, Crossref, arXiv, ACM DL, IEEE Xplore, Semantic Scholar; recherche rétrospective/prospective des citations. Période sans borne inférieure jusqu'au 2026-12-06 inclus; anglais/français, autres langues si traduction fiable. Adapter la syntaxe à chaque index et conserver les requêtes exactes, date UTC, export brut, pagination, limites d'accès.
Familles de requêtes (OR dans chaque groupe, AND entre groupes):
Q1 ("contextual reasoning" OR "multi-context systems" OR "context engineering") AND (dynamics OR inconsistency OR optimization)
Q2 ("cellular sheaf" OR "graph signal processing" OR "sheaf diffusion") AND (consistency OR coordination OR learning)
Q3 (synchronization OR oscillator OR phase) AND ("multi-agent" OR "distributed systems")
Q4 ("invariant confluence" OR CRDT OR "causal consistency" OR "formal verification") AND (coordination OR safety)
Q5 ("paraconsistent logic" OR "belief revision" OR "active inference") AND (context OR agents)
Q6 ("coding agent" OR "software engineering agent") AND (retrieval OR memory OR benchmark OR governance)
Q7 ("contextual intelligence" OR "context dynamics") AND (mathematical OR computational OR theory)
Inclure articles primaires, théorèmes, benchmarks, revues pertinentes, standards; prépublications marquées séparément. Exclure marketing sans méthode, homonymes sans rapport, doublons; conserver motifs d'exclusion texte intégral. Dédupliquer DOI/arXiv puis titre-auteur-année, conserver liens entre versions. Deux évaluateurs indépendants souhaités; un seul actuellement, réserve explicite. PRISMA 2020 adapté au domaine, pas une certification.
Extraction: identifiant, titre, auteurs, année, DOI/URL, requête, date, niveau de lecture, modèle, hypothèses, théorèmes, preuves, données/code, comparateurs, métriques, limites, relation à H01-H04, statut inclusion, motif. Noter les travaux contradictoires; pas de score global arbitraire de qualité. Évaluer séparément validité mathématique, reproductibilité et pertinence externe. Flux identification/dédoublonnage/tri/texte intégral/inclusion avec effectifs réels seulement.
## Repérage ciblé complémentaire effectué
- A17 Stanford Encyclopedia, Paraconsistent Logic, révision 2026: https://plato.stanford.edu/entries/logic-paraconsistent/ — contradictions non explosives; distinguer inconnu et contradictoire.
- A18 Lamport 1978, Time, Clocks and the Ordering of Events: https://www.microsoft.com/en-us/research/publication/time-clocks-ordering-events-distributed-system/ — causalité partielle, ne pas confondre phase et version.
- A19 Shapiro 2011, SEC/CRDT: https://www.microsoft.com/en-us/research/video/strong-eventual-consistency-and-conflict-free-replicated-data-types/ — convergence sous hypothèses, pas garantie de tous les invariants métier.
- A20 Bailis et al 2014, Coordination Avoidance in Database Systems: https://doi.org/10.14778/2735508.2735509 — I-confluence, coordination requise lorsque fusion autorisée viole invariant.
- A21 Bodnar et al 2022, Neural Sheaf Diffusion: https://arxiv.org/abs/2202.04579 — diffusion apprise sur faisceaux, comparateur majeur H01.
- A22 Zhu et al 2026, SWE Context Bench: https://arxiv.org/abs/2602.08316 — réutilisation des expériences entre tâches, complément ContextBench https://arxiv.org/abs/2602.05892.
- M01 Page et al 2021 PRISMA: https://doi.org/10.1136/bmj.n71 — reporting transparent.
Ces notices/résumés ont été repérés par deux lots de recherches web ciblées, pas par export exhaustif des index ci-dessus. Pas de décompte PRISMA fictif; lecture intégrale et vérification bibliographique des A01-A16 encore dues.
## Registre H01-H04 v0.1 (seuils candidats, à figer avant test)
H01: récupération. Comparateurs BM25, dense, hybride+graphe, diffusion sur faisceau (fixe et apprise si faisable). Mesure primaire F1 macro par tâche, même budget de tokens. Gain minimal proposé +0.03 absolu vs meilleur comparateur choisi sur validation. ContextBench: séparation par dépôt; annotations gold exclusivement évaluation. Ablations graphes, cartes, tension.
H02: phase. Processus périodiques observables (cycles de synchronisation, tâches récurrentes), comparer automate/ordre causal, Kuramoto et modèle sans phase. Mesure primaire conflits incompatibles par 100 opérations; réduction proposée 20% vs meilleur comparateur, charge identique; ne pas forcer les phases aux tâches acycliques. Contrôler faux blocages et latence.
H03: contrôle. Même noyau d'autorisation déterministe pour tous les groupes; comparer la détection/anticipation TTC-TIC à règles seules. Mesure primaire propositions incompatibles arrivant au contrôleur par 100 tâches, réduction proposée 20%; zéro action interdite acceptée dans la suite de tests adversariaux (non preuve absolue). Faux refus <= baseline + 2 points; test de fusion concurrente, permissions, révocation, preuve falsifiée.
H04: efficacité. Même modèle, outils, versions et budgets; comparer meilleur context engineering classique à TTC-TIC sur tâches indépendantes et séquences. Critère primaire coût total par tâche acceptée (inclure échecs, indexation amortie selon scénario explicite); réduction proposée 15%, non-infériorité réussite marge 2 points absolus. SWE Context Bench complémentaire, pas preuve collaboration.
Analyse: pilote indépendant pour variance et puissance; taille fixée ensuite; intervalles 95% appariés par bootstrap groupé par dépôt/scénario, correction Holm sur familles confirmatoires; répétitions et graines préfixées; conserver échecs et timeouts. Résultat positif si IC franchit seuil d'effet et garde-fous; négatif si IC exclut effet utile; sinon inconclusif. Mesures secondaires: rappel, précision, tokens, latence p95, temps de reprise, faux blocages. Aucun résultat mesuré. Seuils non encore préenregistrés comme définitifs.
## Contre-exemple de référence
Deux agents débitent chacun 7 d'un stock initial de 10 après lecture du même instantané. Chaque branche laisse 3, mais fusion additive donne -4. La cohérence locale et la convergence des répliques ne garantissent pas le contrat global. Contrôle transactionnel, réservation ou coordination appropriée requis. Aucun score TTC-TIC ne remplace cette garantie.
## Gates
R01.C protocole rédigé; revue systématique et évaluation indépendante non achevées. R01.D: exécuter recherche par index accessible, enregistrer exports, dédoublonnage et sélection; approfondir comparateurs. R02 ne revendiquera aucune nouveauté sans matrice d'équivalence et revue suffisante. Pas de modification KONTeX, master ou research/ttc-v2.
