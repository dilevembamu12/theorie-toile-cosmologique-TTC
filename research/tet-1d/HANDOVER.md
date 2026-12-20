# Reprise de recherche TTC–TET–1D

Date : 2026-12-19
Branche : research/ttc-tet-1d
Base choisie : master
État : R01 documenté ; benchmark local analytique exécuté avec succès. Aucun test physique.

## Décisions
- Préserver l'intuition du porteur : matière nouée → dénouement → état filamenteux → renouement ailleurs.
- Séparer version faible (propagation finie) et version forte (relocalisation indépendante de distance).
- Maintenir la distinction entre TTC existante et nouveaux postulats.
- Ne pas fusionner dans master sans revue.
- Les analogies ne constituent pas des preuves.

## Action réalisée : TTC-TET-1D.R01
Auditer TTC-White-Paper.md et les travaux de phase/enroulement disponibles. Identifier les équations existantes, leurs hypothèses et les éventuelles incompatibilités avec H01–H07. Définir mathématiquement le filament (paramètre intrinsèque, métrique, champs, énergie, conditions aux limites, jonctions). Construire ensuite un modèle témoin local reproductible, avant toute extension non locale.

## Critères de sortie R01
- Table de correspondance avec postulats TTC existants.
- Définitions dimensionnellement cohérentes.
- Liste des nouveaux postulats et observables.
- Protocole de simulation et tests de conservation.
- Aucun résultat présenté comme établi sans preuve.

## Journal
R00 — branche créée et discussion synthétisée.
R01 — formalisation et audit partiel du cadre MCW-1, benchmark local exécuté. Voir R01-FORMALISATION.md et phase_benchmark.py. Audit détaillé des articles de phase/enroulement encore ouvert.
R02 — prochaine action : archéologie scientifique TET, avec sources vérifiées, inventaire des techniques de transduction et matrice de transplantation. Ne pas dupliquer R00/R01. Actualiser ce fichier à chaque étape et conserver les résultats négatifs.

## Référence scientifique obligatoire
Avant toute étape, consulter research/ttc-v2 et appliquer [REFERENCE-TTC-V2.md](REFERENCE-TTC-V2.md). R01 a été réconciliée initialement avec TTC-R02/R07/R13/R23 ; utiliser U_R et les champs cartésiens. La prochaine étape R02 doit respecter ce contrat.

## R01B — 2026-12-19
Notes historiques reçues et auditées dans [R01B-AUDIT-TRANSIT-HISTORIQUE.md](R01B-AUDIT-TRANSIT-HISTORIQUE.md). S1 = transit fini ; S2 = relocalisation globale hypothétique. Les preuves CPT, déterminant chiral et chiffres de débit/latence ne sont pas validés. Référence v2 vérifiée pour le secteur canonique. Prochaine sous-étape proposée R01C : benchmark de non-signalisation M1 et comparaison métrique M2, puis R02 archéologie TET. Aucun nouveau benchmark exécuté pendant R01B. Ne pas fusionner ni réécrire master ou v2.

## R01C
Benchmark local exécuté : 35 cas de non-signalisation conformes. Comparaison métrique analytique. Voir R01C-ACCESSIBILITE.md et r01c_benchmark.py. R02 prochaine étape, aucune validation empirique ni CI.

## R02
Inventaire historique initial et benchmark Fourier global exécuté (N=8,32,128). Voir R02-ARCHEOLOGIE-TET.md. R03 : phase slip et localisation dans réduction cartésienne TTC v2 ; aucune preuve de matière ou transit instantané. Pas de CI.

## R03
Chemin topologique prescrit et benchmark NumPy exécuté sur trois résolutions. Voir R03-ENROULEMENT.md. R03A : stabilité spectrale puis contrôle dynamique local et bilan de travail. R03 non clôturée physiquement ; aucune preuve de matière.

## R03A — 2026-12-19
Voir [R03A-STABILITE-DYNAMIQUE.md](R03A-STABILITE-DYNAMIQUE.md) et [r03a_benchmark.py](r03a_benchmark.py). Seuil spectral analytique Lcrit=π√10 pour n=1 dans secteur découplé ; phase slip dynamique sous potentiel externe localisé, convergence 128–1024 et bilan énergétique, inversion globale numérique réussie. Pas de reconstruction locale, ni validation physique ou CI. Prochaine action R03B : couplage non nul, robustesse et information résiduelle, puis R04. Master/v2 inchangées.

## R03B — 2026-12-19
Voir [R03B-COUPLAGE-ROBUSTESSE.md](R03B-COUPLAGE-ROBUSTESSE.md) et [r03b_benchmark.py](r03b_benchmark.py). Trois champs couplés, seuil spectral conditionnel |λ|≈.628803, commande compacte, convergence et bilan, tests de bruit et distinction globale des états issus de n=±1. Aucun accès local ni transfert de matière démontré. R04 : encodage réversible et lecture locale, transfert causal d'une excitation, puis reconstruction locale. Pas de CI ni validation physique. Master/v2 inchangées.

## R03A
Seuil spectral analytique et benchmark NumPy exécuté : L>π√10 pour winding 1, paramètres normalisés découplés. Voir R03A-STABILITE.md. R03B : dynamique locale et bilan de travail, non exécutés. Pas de CI ni validation physique.

## R03B
Simulation locale exécutée : A=2 transition polygonale unique 1→0 jusqu'à t=20, convergence N=128–1024, bilan énergétique. Voir R03B-DYNAMIQUE.md. R03C inversion temporelle, robustesse, charge et information. Pas de CI ni preuve physique.

## R03C
Test NumPy exécuté : winding 1→0→1, erreur RMS 3.54e-14 avec inversion complète, échec sans vitesses. Voir R03C-REVERSIBILITE.md. R04 : observabilité partielle et encodage. Pas de CI ni validation physique.

## R04
Observabilité instantanée non injective sans restriction ; benchmark SVD Fourier K=8 exécuté en conteneur. Voir R04-OBSERVABILITE.md. R04A : compression des états dynamiques réels et reproduction indépendante R03–R03C. Pas de CI.

## R04A
Exécution conteneur attestée : 33 modes sur 256, RMS retour 1.11105e-4, winding 1. Reproduction partielle R03A/B/C et R04. Voir R04A-COMPRESSION.md. R04B : famille d'états inconnus, capteurs, quantification. Pas de CI.

## R04B
Benchmark conteneur 12 identités : 3 modes restaurent 12 windings mais 1 identité classée ; 33 modes 12/12 et RMS max 1.443e-4. Voir R04B-IDENTITES.md. R04C capteurs, aliasing, quantification et bruit. Pas de CI.

## R04C
Exécution conteneur confirmée : 32 capteurs distribués non quantifiés CCI satisfait, 64 capteurs 12 bits sans bruit CCI satisfait. Voir R04C-CAPTEURS.md. R05 : existence distribuée et accessibilité causale. Pas de CI.

## R05
Benchmark exact onde locale et FFT globale exécuté en conteneur. Voir R05-EXISTENCE-DISTRIBUEE.md. R05A : focalisation locale, énergie et durée. Pas de CI.

## R05A
Six simulations conteneur : absorption locale passive 17.93%, 9.71%, 5.32% pour L=40,80,160 à h=.1. Voir R05A-RECEPTEUR.md. R05B récepteur conservatif et restitution. Pas de CI.

## R05B
12 simulations et inversions globales exécutées : paquet ~15.5% énergie maximale oscillateur L80/160 h=.1 ; fond uniforme <1%. Voir R05B-RESONANCE.md. R05C couplage commutable, travail, banque de résonateurs et restitution locale. Pas de CI.

## R05C
Deux simulations exécutées : verrouillage 20 unités, énergie stockée ~15.3% à h=.1, travail net .6556% E0, résidu <1e-5 à h=.1. Voir R05C-VERROU.md. R05D restitution canal vide et banque multimode. Pas de CI.

## R05D
16 captures et 16 restitutions exécutées en conteneur. Rang 4 dès M2, restitution directe faible. Voir R05D-RESTITUTION.md. R05E optimisation couplages et décodeur. Pas de CI.

## R05E
384 reconstructions linéaires exécutées, meilleur F moyen 97.9563% avec 5 sites T50. Décodeur synthétique séparé. Voir R05E-CONTROLE-INVERSE.md. R05F intégration capture réelle, bruit, commandes bornées, travail brut et convergence. Pas de CI.

## R05F
48 reconstructions exécutées en conteneur. Capture réelle et décodage exact sans bruit, écrêtage ±.5 dégrade F à 66.18% h=.4 et 12.30% h=.2. Bilan destination vérifié. R05G optimisation bornée réelle et convergence. Voir R05F-INTEGRATION.md.

## R05G
24 optimisations et 24 comparaisons exécutées. F ORC 96.57/98.87/96.72% h=.4/.2/.1. Destination isolée, convergence non démontrée. Voir R05G-OPTIMISATION.md. R05H capture réelle, bruit, travail et convergence. Pas de CI.

## R05H
72 reconstructions et replays exécutés localement. F moyenne 94.45–95.80%, erreur max .303, résidu destination 3.17e-15. Normalisation oracle, pas de certification stricte. Voir R05H-CERTIFICATION.md. R06 adressage causal. Pas de CI.

## R06A
CAC DFT abstrait, 16000 réalisations exécutées, 240000 décisions corrélées. Voir R06A-ADRESSAGE.md. R06B récepteurs locaux et canal causal. Pas de CI.
