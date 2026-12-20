# R05H — Certification intégrée
Références relues intégralement R07 2f09b0dba4857f3501e4c215d00879331fb8b333 et R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. 72 reconstructions et replays exécutés localement. L80, h=.4,.2,.1, capture Verlet R05D M2 sur quatre paquets bruts (pas QR), calibration C et capture indépendante de huit combinaisons seed42. Normaliser mémoire et cible par norme énergétique de l'entrée (normalisation oracle, limitation). Bruit absolu de norme eps, mêmes directions seed42 entre résolutions. Destination R05G profils gaussiens .6, 5 sites, T50, 101 impulsions, régularisation .0009, borne ±.2. Résultats h,eps,F moyenne, erreur moyenne/max, E/Ecible, W+/W-, fraction active :
.4 0 .95801736 .21113184 .25433404 .89271561 .66073021 -.21437240 .04455446
.4 .001 .95792706 .21153110 .25462679 .89896940 .67047068 -.22098598 .04603960
.4 .01 .94450316 .25002804 .28375555 .94315680 .77939584 -.30781744 .06014851
.2 0 .95629725 .21799974 .27907255 .87023443 .68269300 -.24757578 .04950495
.2 .001 .95638700 .21827237 .27928068 .87502491 .68975880 -.25224635 .05049505
.2 .01 .94764180 .24554341 .29910838 .91793300 .73822134 -.27925484 .06039604
.1 0 .95560152 .22016371 .28555828 .86514720 .68115039 -.24857679 .05049505
.1 .001 .95567850 .22041740 .28569223 .86955669 .69062882 -.25585047 .05148515
.1 .01 .94751068 .24661219 .30252918 .90816519 .72991413 -.27583153 .05940594
Max résidu destination 3.16414e-15, replay max 9.99201e-16. Travail positif/négatif classé par impulsion simultanée, pas par actionneur. E cible=.5. Pas de preuve convergence continuum, ni bilan source/transport, ni certification identité générale.
Reproduction : reprendre R05D U,P bruts, capture M2 sans orthonormalisation, C=concat(q*om,r).T. rng=default_rng(42); A=rng.normal(size=(4,8)); A/=norm(A,axis=0); noise=rng.normal(size=(4,8)); noise/=norm(noise,axis=0). Capturer A.T@U,A.T@P. target=state(A.T@U,-A.T@P).T selon R05G; scale=norm(target,axis=0); target/=scale; mem/=scale. Construire H selon R05G. G=vstack(H,.03*I); Q,R=qr(G,mode='reduced'); goal=state(U,-P).T@solve(C,mem+eps*noise). Pour chaque y, lsq_linear(R,Q.T@r_[y,zeros(505)],bounds=(-.2,.2),tol=1e-8). Replay chronologique : reshape commandes (8,5,101), k=100..0, dp=cmd[:,:,k]@profiles; W=h sum(p*dp+dp²/2), p+=dp; si k>0 propagation FFT exacte .5 (cos(w*.5),sin(w*.5)/w). Comparer state final à H@cmd.T. 
R06 : adressage causal, sélectivité et interférences entre destinations. R05H ne satisfait pas une certification stricte d'identité (erreur max .303), normalisation oracle à supprimer. Pas de CI.