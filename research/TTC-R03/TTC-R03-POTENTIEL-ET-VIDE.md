# TTC-R03 — Classification du potentiel et du vide

Sources : TTC-R01 et TTC-R02, même branche. Hypothèses : Γ²=s=X²+Y²≥0, T réel, v=vΓ>0, w=vT. Analyse classique homogène, sans température, gravité ni corrections quantiques.

## Forme unifiée
U=α(s−v²)²/4+β(T−w)²/2+λ(T−w)(s−h)+ds.
Original : h=0,d=λw. Révisé : h=v²,d=0. [h]=E²,[d]=E².
Pour β≠0, A=α−2λ²/β, B=αv²−2λ²h/β−2d, C=αv⁴/4−λ²h²/(2β), T*=w−λ(s−h)/β.
Identité exacte U=β(T−T*)²/2+As²/4−Bs/2+C.
Les points stationnaires en cartésiennes satisfont T=T*, X(As−B)=Y(As−B)=0.

## Classification exhaustive pour β>0
| A | B | Origine s=0 | Cercle s=B/A | Borné inférieurement |
|---|---|---|---|---|
| + | + | selle | minimum global | oui, coercif |
| + | 0 | minimum quartique | absent | oui, coercif |
| + | − | minimum global strict | absent | oui, coercif |
| 0 | − | minimum global strict | absent | oui, coercif |
| 0 | 0 | vallée entière T=T* | tous s≥0 | oui, non coercif |
| 0 | + | selle | absent | non |
| − | − | minimum local strict | selle radiale | non |
| − | 0 | selle dégénérée | absent | non |
| − | + | selle | absent | non |

Preuve : dans les coordonnées locales (X,Y,T−T*(s)), le signe des variations est celui de la somme d'un carré positif et du polynôme F(s)=As²/4−Bs/2+C. À l'origine, F(s)−F(0)=−Bs/2+As²/4. Au cercle, F(s)−F(B/A)=A(s−B/A)²/4. Coercivité quand A>0 ou A=0,B<0, puisque s borné implique T* borné. Le minimum vaut C−B²/(4A) pour A>0,B>0 et C à l'origine dans les branches stables restantes hors vallée constante. Pour A<0,B<0, toute trajectoire continue vers s→∞ traverse s=B/A; sa barrière minimale est −B²/(4A)>0, atteinte le long de T*. Ce minimum local n'est pas un faux vide d'une théorie globalement stable : le modèle est non borné et nécessite une complétion physique avant interprétation.

## β négatif ou nul
β<0 : toujours non borné inférieurement (T→∞ à s fixé). Pour classifier les extrema, appliquer la table β>0 à −U, donc (−A,−B,−β), et échanger minimum et maximum. A=B=0 : vallée de maxima globaux. Les selles restent selles.
β=0,λ≠0 : non borné car coefficient de T non nul pour s≠h. Si h>0, stationnaire uniquement sur cercle s=h, T=w+[α(v²−h)/2−d]/λ; hessienne radiale-tension de déterminant −4λ²h<0, selle. Si h=0, axe X=Y=0 stationnaire pour tout T : minimum local non strict si c(T)=−αv²/2+λ(T−w)+d>0; maximum local non strict si c(T)<0; selle si c(T)=0 (choisir des variations de T d'ordre radial pour dominer le terme quartique). Pas d'autre stationnaire. Le code indique cette sous-classification symboliquement par split_by_B_of_T.
β=λ=0 : T libre, U=αs²/4−(αv²−2d)s/2+C. Appliquer la classification du polynôme seul : à s=0 le signe de −B (ou α si B=0) donne min/max; à s=B/α>0 le signe de α donne min/max; α=B=0 tout est plat. Les extrema ne sont pas stricts dans T. Borné si α>0 ou α=0,d≥0.

## Comparaison historique/révisée
Original : B=αv²−2λw. Le vide annoncé (v,w) n'est pas stationnaire pour λ≠0. Le cercle stable, s=B/A, exige β>0,A>0,B>0. Si B≤0, le vide peut être symétrique (s=0). Le potentiel original peut être négatif même s'il est borné; soustraire son minimum est un choix de référence en espace plat, mais en gravitation cela modifie la constante cosmologique effective.
Révisé : B=Av², C=Av⁴/4, F=A(s−v²)²/4. β>0,A>0 donne exactement le cercle de vide s=v²,T=w et U=0. A=0 donne un continuum non compact de minima (T=T*), et non un vide isolé radialement. A<0 donne un minimum local symétrique à s=0 et un cercle selle s=v², puis U→−∞; barrière ΔU=−Av⁴/4. Exemple adimensionné α=β=λ=v=1,w=0 : ΔU=1/4 et le prétendu vide brisé est une selle.
La limite A→0⁺ à v fixé n'est pas une transition thermique démontrée : elle aplatit radialement le potentiel; la valeur v ne tend pas vers zéro.

## Hessienne et spectre homogène minimal
Axe : diag(−B,−B,β). Cercle s=p²>0 : rotation choisie X=p,Y=0, H=[[2αp²,0,2λp],[0,0,0],[2λp,0,β]]. Déterminant du bloc non angulaire=2p²βA. Pour métrique cinétique minimale, valeurs propres m±²=(2αp²+β±sqrt((2αp²−β)²+16λ²p²))/2, et mode de phase nul. Pour l'extension R02 la métrique cinétique doit être prise en compte (problème généralisé H u=m² g u). Le mode angulaire reste nul à ce vide.
À B=0,A>0, l'origine est un minimum quartique malgré deux masses quadratiques nulles; la hessienne seule ne tranche pas la stabilité des cas dégénérés.

## Brisure spontanée et transitions
À A>0, β>0 fixes, en faisant varier B, s_min=max(0,B/A), F_min=C−max(B,0)²/(4A). La dérivée seconde en B du terme de condensation (C retranché) saute à B=0. C'est une bifurcation continue de Landau à température non spécifiée, pas une preuve de transition cosmologique. Le modèle stable quartique n'a pas de coexistence de deux minima distincts symétrique/brisé séparés par une barrière. Une transition du premier ordre nécessiterait un mécanisme supplémentaire (p.ex. terme sextique stabilisant avec quartique négatif, ou corrections thermiques calculées); pas d'adoption dans R03.

## Validation
Les 16 tests unittest locaux couvrent identités symboliques, hessiennes, branches β positives/négatives/nulles, cas critiques, barrière, bifurcation et 24 minimisations BFGS (3 modèles × 8 points initiaux, graine fixe), plus une trajectoire de divergence. Les tests numériques sont des exemples, les classifications reposent sur la preuve algébrique. Les valeurs numériques sont adimensionnées. Près des frontières, utiliser des paramètres rationnels plutôt que des comparaisons flottantes exactes. Pas de simulation PDE, de transition thermique, de tunnel quantique ou de validation observationnelle.
Reproduire : pip install -r requirements.txt ; python -m unittest -v test_potential.
Le modèle de référence demeure K=Γ² et U_R avec β>0, A>0, v>0. Aucun changement de master.
