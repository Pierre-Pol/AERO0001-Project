# Comprendre le projet et les figures

## Organisation générale

`main.py` prépare d'abord les simulations numériques, parce que la correction de ligne portante repose sur la pente de portance 2D des polaires XFOIL visqueuses. Il traite ensuite les données du laboratoire, valide les méthodes et construit les comparaisons. Les résultats sont calculés indépendamment des autres groupes puis conservés localement.

| Fichier | Calcul ou rôle | Résultat utilisé par |
|---|---|---|
| `main.py` | Orchestration et contrôle des caches | Tous les calculs et graphes |
| `parametres.py` | Géométrie, propriétés de l'air, blocage et paramètres numériques | Toutes les méthodes |
| `cache.py` | Empreintes des entrées et validation des sorties | Lanceur, programme principal et convergence |
| `lancer_xfoil.py` | XFOIL non visqueux et visqueux, relances et stockage | Polaires et profils générés |
| `polaires.py` | Lecture des séries générées et sélection de l'incidence Cp la plus proche | LLT et figures |
| `ligne_portante.py` | Pente 2D sur 0 à 5 deg et LLT locale à 30 modes | Correction de l'incidence expérimentale |
| `soufflerie.py` | Blocage, projection des forces, moment et intégrale du sillage par essai | Résultats individuels |
| `statistiques.py` | Moyennes, écarts-types et effectifs par condition et position | Tableaux et figures |
| `panneaux.py` | Hess-Smith, tangence et condition de Kutta | Cp, vitesse extérieure, Cl et Cm |
| `couche_limite.py` | Thwaites, Michel et zéros de Cf | Transition, séparation et recollement |
| `validation.py` | Convergence Hess-Smith et sensibilité de Cdp | Contrôles et figure 03 |
| `xfoil_convergence_viscous.py` | Convergence du maillage XFOIL et couverture des incidences | Figures 11 et 12, deux tableaux de convergence |
| `llt_convergence.py` | Convergence des modes impairs de Fourier, incidence induite locale | Figure 13 et tableau LLT |
| `graphiques/figures.py` | Théorie du profil mince, comparaison des modèles et mesures | Figures 01 à 09 |
| `tests.py` | Vérification des propriétés physiques, de la lecture et des caches | Contrôles unitaires et intégration |

## 1. Dispositif et corrections (slides 1 à 3)

Figures 01 et 02. Les 39 prises sont situées à 0,545 m de la base et décrivent une section de l'aile. Le débit traverse une veine partiellement occupée par le modèle; le blocage solide corrige la vitesse de référence avec le volume du profil. Le plateau sert séparément à modéliser l'aile par symétrie dans la correction 3D (allongement effectif 4,8).

L'incidence induite incline le vent local. L'incidence effective est l'incidence géométrique moins l'incidence induite. La LLT utilise la pente des polaires XFOIL visqueuses propres à chaque Reynolds : la comparaison avec XFOIL n'est donc pas entièrement indépendante. À grande incidence cette correction linéaire devient approximative. Les points à 20 deg géométriques portent une marque d'extrapolation.

Les 83 essais de pression retenus (45 à faible Reynolds et 38 à haut Reynolds) sont filtrés à 0, 5, 10, 15, 18 et 20 deg. Les incidences négatives et 22 deg sont exclues conformément au périmètre décidé. Les 12 sillages sont traités séparément avant moyenne.

## 2. Validation numérique (figures 03, 04, 11, 12, 13)

Hess-Smith : à 5 deg, comparer Cl obtenu par l'intégration de pression et par Kutta-Joukowski pour 40, 80, 160, 320, 640 panneaux. Le résidu de traînée non visqueuse diminue. La comparaison Cp à 7,5 deg avec XFOIL non visqueux utilise la même géométrie PS5 fermée. 

LLT : `llt_convergence.py` calcule l'incidence induite locale à 10 deg d'incidence géométrique, avec 5, 10, 20, 30, 40 et 60 modes impairs, en utilisant les pentes 2D de chaque Reynolds expérimental. La figure 13 représente l'erreur relative par rapport à 60 modes en échelle logarithmique (l'erreur exactement nulle à 60 modes n'est pas tracée). Les erreurs à 30 modes sont d'environ 0,000077 % et 0,000104 %, inférieures au seuil numérique choisi de 0,001 %. 30 est le premier nombre testé satisfaisant ce seuil aux deux Reynolds. Ce choix conservateur n'est pas une exigence du cours ni une preuve de validité physique de la correction 3D. La LLT est linéaire : en changeant l'incidence géométrique non nulle, l'erreur relative conserve la même valeur. Les 30 modes correspondent aux indices de Fourier impairs de 1 à 59.

XFOIL visqueux : le fichier `xfoil_convergence_viscous.py` teste 100, 160, 240, 320, 340, 350, 360 noeuds, uniquement pour les deux Reynolds expérimentaux, Ncrit = 9, 0 à 20 deg par 0,5 deg. La figure 11 compare les écarts relatifs de Cl, Cd et Cdp à 15 deg par rapport à 360 noeuds, avec un seuil de 1 %. Cette valeur de référence est un maillage fin, pas une solution exacte. La figure 12 compare le nombre de points acceptés à 250, à 500 et après les relances ciblées à 500 avec VACC = 0 si nécessaire. Les deux premiers résultats correspondent à des balayages complets, le dernier à la série assemblée après relances. Toute ligne manquante est signalée; un point n'est pas extrapolé artificiellement. Le seuil relatif de maillage est un choix d'analyse, distinct du seuil d'affichage statistique.

320 noeuds est le premier maillage testé dont les trois coefficients sont simultanément à moins de 1 % de la référence à 15 deg, pour les deux Reynolds. Le Cdp au faible Reynolds présente toutefois une oscillation à 340 noeuds; ce test à une incidence ne démontre pas une indépendance parfaite du maillage sur toute la polaire. 250 est un plafond, pas le nombre d'itérations réalisées. Les points acceptés sont conservés lorsqu'on réessaie un point manquant à 500, puis éventuellement avec VACC = 0. L'utilisation de ce dernier est justifiée dans le [manuel XFOIL](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) : le seuil de termes négligés dans le système de Newton n'affecte pas la solution finale convergée. Les 41 points (0, 0,5, ... 20 deg) sont des incidences distinctes, pas des panneaux. On obtient ici 82 points sur 82 pour les deux Reynolds expérimentaux, après relances.

La qualité physique est ensuite confrontée aux mesures : symétrie à alpha nul, traînée positive, transitions admissibles, évolution des pressions et du frottement. La convergence n'est pas une garantie de validité après séparation. Les polaires brutes, journaux et diagnostics sont dans `calculs_xfoil/`. Les effets du Reynolds sont comparés directement dans les figures de portance, de traînée, de transition et de finesse; les autres Reynolds ne sont plus simulés ni utilisés.

## 3. Pression et moment (slide 4)

Figures 05 et 06_Cm. La dépression extrados apparaît en haut de l'axe Cp inversé. Pour toutes les incidences expérimentales retenues, le programme cherche la distribution XFOIL convergée la plus proche de l'incidence effective sur la grille de 0,5 deg; il ne la superpose pas si l'écart dépasse 0,25 deg. Hess-Smith est calculé à la même incidence lorsqu'une distribution XFOIL est tracée. Les marqueurs indiquent les transitions de la polaire. Le moment résulte de l'intégration des pressions avec le bras de levier par rapport au quart de corde. Les pressions proches du bord d'attaque peuvent beaucoup changer avec l'incidence. La moyenne des minima individuels peut différer du minimum de la courbe Cp moyenne.

## 4. Portance et décrochage (slide 5)

Figure 06_Cl. La théorie du profil mince donne Cl = 2 pi alpha en radians et Cm au quart de corde nul. Hess-Smith tient compte de l'épaisseur mais ignore le décollement visqueux. Comparer les pentes au début puis la perte de portance. Le maximum expérimental échantillonné est à 18 deg géométriques; avec un seul essai à 18 deg et des angles espacés, la position exacte du décrochage est indéterminée. XFOIL peut surestimer la portance quand le profil expérimental décroche. Ne pas supprimer un résultat seulement parce qu'il diffère de l'expérience.

## 5. Couche limite (slide 6)

Figures 07. Thwaites décrit la couche limite supposée laminaire sur la vitesse extérieure donnée par Hess-Smith. À vitesse adimensionnelle imposée, le Reynolds disparaît du critère de séparation. La courbe de séparation est hypothétique si la couche restait laminaire; si Michel prédit une transition avant cette zone, elle n'est pas une séparation turbulente réelle. Michel n'est pas prolongé au-delà de la séparation laminaire. XFOIL prédira la transition attachée ou séparée selon son modèle. À x/c = 1, pas de transition avant le bord de fuite. Le passage de Cf positif à négatif indique une séparation, et le retour à positif un recollement éventuel. Sur le graphe de Cf, les triangles identifient les séparations (vers le bas) et les recollements (vers le haut) lorsque les zéros sont encadrés; les losanges identifient la transition. Les courbes à alpha nul permettent de comparer l'apparition de la bulle au faible Reynolds et son absence éventuelle au haut Reynolds.

## 6. Traînée et sillage (slide 7)

Figures 06_Cdp et 08. La projection de traînée de pression combine des contributions qui peuvent presque se compenser. Les valeurs négatives mesurées ne sont pas arbitrairement corrigées; les sensibilités diagnostiques à l'incidence sont imprimées. Pour le sillage, la vitesse extérieure est estimée pour |y| >= 0,03 m. Le déficit de quantité de mouvement donne Cd sous hypothèses de pression rétablie et d'écoulement localement 2D. Les 12 intégrales donnent environ 0,009326 en moyenne, écart-type 0,0000874 et Re moyen 689 751. La station de mesure et le Reynolds diffèrent du cas XFOIL 677 000. La soustraction des deux mesures expérimentales de traînée (pression et totale) ne donne pas un frottement fiable. La décomposition XFOIL estime le frottement par Cd-Cdp; si le résultat est négatif, elle est signalée comme incohérente et n'est pas tracée comme frottement.

## 7. Reynolds, finesse et conclusions (slides 8 et 9)

Figures 09 et 06_Cl (ainsi que 06_Cdp et 07 pour les effets du Reynolds). La finesse utilise Cd total, et demeure principalement numérique (la mesure Cobra couvre une condition). Le Ncrit est fixé à 9, hypothèse de transition pour la soufflerie, et les deux Reynolds expérimentaux sont calculés au même pas de 0,5 deg. Les absences interrompent les courbes et ne prouvent pas le décrochage. La meilleure méthode dépend de la grandeur et du domaine de validité. Discuter la portée de la théorie potentielle, de la couche limite attachée et de la séparation. L'écart-type des répétitions n'est pas l'incertitude expérimentale totale.

## Lecture des tableaux

Dans `resultats/`, `essais.csv` et `traversees.csv` gardent les calculs individuels, `coefficients.csv` les charges, `pressions.csv` les Cp, `cobra.csv` les intégrales, `profil_cobra.csv` les vitesses normalisées à même position. Les angles sont en degrés, les vitesses en m/s, la coordonnée y du sillage en m et les coordonnées des prises en fractions de corde. Les colonnes `_std` contiennent les écarts-types d'échantillon; une case vide indique un essai unique. Les barres représentent un écart-type lorsque s >= 1 % de la valeur absolue de la moyenne et s > 0. Au zéro, un écart-type non nul reste visible sans division par zéro. Aucun seuil absolu supplémentaire n'a été fixé pour l'affichage expérimental. Les deux tables `xfoil_convergence_*.csv` documentent la validation XFOIL. `llt_convergence.csv` conserve le nombre de modes, la pente 2D, l’incidence induite, sa référence et l’erreur relative.
