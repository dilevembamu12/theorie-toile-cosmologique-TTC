# TTC-TIC-R02.A — Extraction initiale MCW-1 et matrice de transfert
Date 2026-12-06. Source figée 48a904a6326585eec9eceb72c87c6761673c8ebb.
Sources effectivement consultées: TTC-White-Paper.md lignes 1–230 (sections 1–2, version 1.0 du 13 juillet 2026), README.md blob a14bb142bff306dc23950e2aa50fea2de47ae2b8, research/TTC-R23/TTC-R23-CHECKPOINT-01.md blob 1cb585de74bf3d4df2d010f93f64b05cd30e235c. Recherche de commits lagrangian/R06/R22 sans résultat; équations canoniques révisées R06/R22 et implémentation BdG non inspectées. Extraction partielle, ne pas assimiler MCW-1 historique au modèle canonique révisé.
## Source historique
W=(Gamma,Phi,T). Signature (-,+,+,+).
L=-1/2 (dGamma)^2 -1/2 Gamma^2(dPhi)^2 -1/2(dT)^2-U.
U=alpha/4(Gamma^2-vG^2)^2+beta/2(T-vT)^2+lambda*T*Gamma^2.
EL: Box Gamma-Gamma(dPhi)^2-alpha Gamma(Gamma²-vG²)-2lambda*T*Gamma=0; div(Gamma² grad Phi)=0; Box T-beta(T-vT)-lambda Gamma²=0.
## Vérification algébrique indépendante (MCW-1 historique, non correction du dépôt physique)
dU/dGamma=Gamma[alpha(Gamma²-vG²)+2lambda T]; dU/dT=beta(T-vT)+lambda Gamma². Le point (vG,vT) n'est généralement pas stationnaire. Pour beta>0, élimination T*=vT-lambda Gamma²/beta. Ueff=alpha/4(Gamma²-vG²)^2+lambda vT Gamma²-lambda² Gamma^4/(2beta). Quartique strictement positive si alpha>2lambda²/beta; condition suffisante de coercivité pour Gamma,T réels. Branche non nulle Gamma²=(alpha vG²-2lambda vT)/(alpha-2lambda²/beta), si dénominateur et numérateur positifs. Hessien H=[[alpha(3Gamma²-vG²)+2lambda T,2lambda Gamma],[2lambda Gamma,beta]]. Au point non nul stationnaire H11=2alpha Gamma², det=2Gamma²(alpha beta-2lambda²). Ce contrôle n'est pas une certification de stabilité dynamique PDE. Dimensions naturelles en 4D, [Gamma]=[T]=E, [Phi]=1: [alpha]=1, [beta]=E², [lambda]=E. Divergence avec dimensions écrites dans le White Paper; possible correction déjà présente dans TTC-R, à vérifier sans modifier cette branche.
## Matrice
M01 opérateur Box -> Laplacien de graphe ou opérateur temporel discret: analogie, passage hyperbolique vers gradient dissipatif non équivalent.
M02 Gamma² grad Phi -> poids de phase dépendant d'amplitude; phase uniquement si cycle observable.
M03 quartique -> potentiel organisationnel candidat, pas de justification métier automatique des minima multiples.
M04 lambda T Gamma² -> couplage bidirectionnel; T signé historique distinct du résidu non négatif.
M05 symétrie globale Phi+c -> invariance globale des phases, conservation seulement pour dynamique et frontières adaptées; ne pas promettre conservation de l'information.
M06 Hessien -> sensibilité locale d'une fonction objectif, pas probabilité de bug.
M07 perturbations/modes propres -> linéarisation et spectre; preuve source BdG à inspecter.
M08 géométrie/courbure -> recherche, aucune équivalence établie.
## Candidat discret à étudier en R02.B (pas équations TTC historiques)
Sur graphe fini non orienté, variables g_i,t_i réelles sans dimension, theta_i sur cercle pour processus cycliques observables. E=sum_i U_i(g_i,t_i)+sum_edges [a/2(g_i-g_j)^2+b/2(t_i-t_j)^2+c g_i² g_j²(1-cos(theta_i-theta_j))], coefficients non négatifs, U_i quartique borné selon conditions ci-dessus. Poids phase choisi par nous, pas discrétisation exacte de Gamma² grad Phi. Variante gradient x'=-grad E donne E'=-||grad E||² pour paramètres fixes, non équivalence Euler-Lagrange. Autorisations et références KCC externes, invariants durs via contrôleur. Phase optionnelle. Ne pas utiliser ce candidat pour définir intelligence ou vérité.
## Checkpoint
R01-R22 22/37 historique; CI 449 tests au run 47563110921; courbure 270/288, BdG 224/228 cumulé répétitions; 174 réserves, 62 exigences à réconcilier. Checkpoint précise approximation périodique GPP R22, pas validation canonique ni stabilité globale. Aucun nouveau calcul physique, aucune modification TTC-R.
## Gates
R02.A partiel: source historique inspectée et contrôles algébriques rédigés; inventaire canonique révisé, unités, perturbations et code restent à retrouver via historique ou index de fichiers. R02.B après réconciliation de ces sources: transfert explicite, discrétisation et comparaison aux modèles classiques. R01 réserves maintenues. Aucun théorème original revendiqué, aucun test numérique exécuté.
