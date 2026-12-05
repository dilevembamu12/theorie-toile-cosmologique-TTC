# TTC-R23-CHECKPOINT-01 — Suspension scientifique et transition KONTeX Rust

Etat: recherche suspendue volontairement, R23 ouverte; R24-R37 non clôturées.
Branche de travail: research/ttc-v2. Ne pas modifier master.
Dernier état des preuves avant ce document: cb69aaed77d2e8c3fff915208cf9009046a6f4fe.

## Acquis et limites
- R01-R22: 22/37 clôturées selon le registre historique; 174 réserves et 62 exigences historiques à réconcilier, non déclarées levées.
- Dernière validation CI connue: 449 tests, run 47563110921, commit d8ee1bc49575f89301837643f38455094bd5a5db.
- Courbures: 270/288 conformes. BdG: 224/228 conformes cumulés (configurations répétées, non indépendantes).
- Validation temporelle: 6/6 expériences, 36/36 comparaisons non linéaires exécutées; horizons non linéaires courts.
- F01 L30/L40: 36/36 modes conformes. Premier mode non translationnel: variation L30 vers L40 <1% dans les trois régimes.
- L50 attractif et libre: 6/6 modes chacun; fréquences 0.2510140496825381 et 0.2893925675402399; erreurs prédictives cubiques 0.0479633% et 0.0470508%. Pics RSS 1122.80078125 et 1118.875 Mio.
- Ces validations concernent une approximation périodique GPP R22, pas une preuve de la théorie canonique ni de stabilité globale. Positivité numérique non certifiée; signes quasi neutres, identité des branches propres, limite continue et domaine infini non démontrés.

## Sources à reprendre
- bdg-benchmark-complete.json; bdg-precision-complete.json
- bdg-temporal-benchmark-complete.json; bdg-oscillation-complete.json
- bdg-domain-complete.json; bdg-domain-extrapolation-preliminary.json
- bdg-L50-pilot-complete.json; bdg-domain-extension-partial.json
- BDG-DOMAIN-CONVERGENCE-PROTOCOL.md

## Calculs externes encore ouverts
Run 47580326788, commit 97525cb648b96780cf5562b33fd3073a37d93d3d:
- job 145863054265 libre L50: terminé, JSON archivé au commit cb69aaed.
- job 145863053946 répulsif L50: en cours au dernier contrôle.
- job 145863054202 attractif L60: en attente au dernier contrôle.
Laisser terminer ces calculs GitHub déjà soumis; aucun nouveau calcul à lancer durant la suspension.
A la reprise: récupérer les deux journaux, archiver JSON, contrôler les gates scientifiques indépendamment du statut CI, comparer aux prédictions figées edd1871, examiner les ressources, puis décider L60 libre/répulsif. Vérifier les artefacts avant expiration (rétention configurée 30 jours; ZIP non inspectés).
Point de reprise: R23.A.07.F.06.A puis F.07; conserver les réserves A.05.

## Contrat de transition vers KONTeX Rust (proposition, pas architecture auditée)
1. Auditer les deux dépôts et établir la matrice dépendance / preuve / version / réserve.
2. Distinguer fonctions métier, abstractions mathématiques et hypothèses physiques; ne pas supposer une équivalence.
3. Préserver le comportement existant par tests de caractérisation; définir interfaces versionnées et implémentations interchangeables.
4. Isoler les modules scientifiques expérimentaux derrière des fonctionnalités désactivées par défaut; pas de certification implicite.
5. Ne pas imposer à KONTeX les 37 étapes comme précondition globale. Bloquer uniquement un composant dont la dépendance scientifique précise n'est pas satisfaite.
6. Ne pas modifier le dépôt KONTeX avant audit et validation de l'architecture cible.

Aucune nouvelle validation CI n'est revendiquée pour ce document. Les résultats en attente ne sont pas encore récupérés. Cette suspension ne clôture aucune réserve.
