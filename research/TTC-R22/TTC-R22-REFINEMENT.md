# TTC-R22.D.2 - Raffinement et evolution prolongee

Protocole: GPP periodique, source moyenne soustraite, eta=1, M=8, largeur=4. Sept simulations; 32^3 et 48^3, L=24 et 36, dt=.04 et .02, T=8 et 24. Le pas Strang optimise reutilise le potentiel a densite inchangee apres la phase finale; equivalence verifiee contre le solveur R22.D. Diagnostics echantillonnes 40 fois, non maxima continus. Le premier lancement groupe a depasse le temps limite; les experiences ont ensuite ete calculees et sauvegardees individuellement.

A T=8 le rayon passe de 2.6341789807 a 2.6341707287 apres double raffinement. Erreur energetique maximale echantillonnee 1.3500432e-5 dans ce dernier cas. Reduction du pas seule: facteur 3.999. Fraction centrale discrete r<=2: .602716 vs .576176 apres raffinement spatial (ecart relatif 4.4034%). Le seuil spectral depend du maillage; sa diminution ne prouve pas seule une convergence complete. A dx=.75, L=36 donne R=2.56343435 (ecart 2.6856%).

A T=24, R=4.51612146 (48^3) et 4.51698437 (32^3); la fraction centrale fine vaut .10594619. Entre T=12 et 24, les fractions echantillonnees couvrent .0568276 a .4326945. L'etat central transitoire ne constitue pas une preuve de relaxation asymptotique. La liaison isolee et la formation de halo ne sont pas validees. Le cas attractif et le cas libre sous-resolus de D ne sont pas corriges ici. Le raffinement conjoint et la variation de boite sur longue duree restent ouverts.

Reproduction: python ttc_refinement.py (ou noms des cas en arguments); python -m unittest discover -v. 40 tests locaux reussis, dont 12 nouveaux; certains controles utilisent les benchmarks enregistres, un test recalcule une evolution courte. Aucune publication GitHub ni CI nouvelle. R21 demeure ouverte.
