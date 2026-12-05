# R22.G — Rotation et projection gravitationnelle

Le champ de R22.F est réévolué sans modification des sources précédentes : boîte périodique L=24, masse scalaire 8, eta=1, huit paquets cohérents, graine 42. Trois expériences : sans baryons (32³, dt=.04), disque statique M=2,a=1.5,b=.5 (32³,dt=.04), même disque (48³,dt=.02). T=8, diagnostics à t=6,7,8. Aucun profil NFW imposé.

## Diagnostic dynamique
La dérivée du potentiel scalaire périodique est obtenue spectralement (i k Phi_k), puis interpolée trilinéairement sur 256 azimuts dans le plan z=0. Les rayons 1,2,3,4,5,6,8 sont mesurés autour de l'origine baryonique fixe (même origine dans le témoin). v²=R moyenne(dPhi/dR), contribution analytique du disque M R²/(R²+(a+b)²)^(3/2). La dispersion azimutale de v² et la fraction de forces radiales sortantes sont enregistrées. Ce n'est pas une intégration d'orbites, ni une preuve d'équilibre ou de stabilité. Le gradient inclut la soustraction de la densité moyenne périodique. Les vitesses sont adimensionnées.

## Projection
Mproj est l'intégrale de rho=|psi|²/(4pi) dans un cylindre de rayon R traversant la boîte selon z. Quadrature d'ouverture sous-cellulaire 8x8 à densité constante dans chaque cellule. Mcontrast=Mproj-M*pi*R²/L². On enregistre séparément 4 Mproj/R et 4 Mcontrast/R, proxies adimensionnés de c² alpha pour une lentille mince axisymétrique en G=1. Le premier ignore le fond soustrait, le second est un diagnostic de contraste, pas le calcul complet du lentillage périodique (cisaillement, images et géométrie de distance absents). Aucun terme baryonique n'est inclus dans ces proxies scalaires. Le disque intervient néanmoins dans l'évolution du champ. Pas de calibration physique de c, pas de mesure d'angle, pas de confrontation observationnelle. La projection positive est monotone, le contraste ne l'est pas nécessairement.

## Résultats
A t=8, le disque affiné donne v=1.2974 à R=3, 1.0093 à R=8 : baisse de 22.2%. La masse projetée scalaire est 5.1009 et 7.8151 aux mêmes rayons. La courbe n'est pas stationnaire sur t=6..8. Le double raffinement change v² d'environ 2.72% au maximum (R=1, rapport grossier/fin); le rayon intérieur n'est couvert que par deux cellules radiales dans la grille fine. La variation du rayon projeté, la dépendance à la boîte et aux phases ne sont pas établies globalement. Pas de preuve d'orbites stables, d'isolement, de halo durable ou de lentillage observé.

## Reproduction
python ttc_observables.py reproduit les trois expériences; python -m unittest discover -v exécute les 71 tests cumulés, dont dix nouveaux. Les tests de benchmark lisent les résultats enregistrés; ils ne refont pas chacun les simulations longues. Les tests analytiques couvrent le fond uniforme, la contribution baryonique, la somme des forces, la projection gaussienne, les proxies et les entrées invalides. Les réserves R22.D, R21.G restent ouvertes.
