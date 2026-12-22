# Comprendre le projet et les figures

## Comment suivre le calcul

Commencer par `main.py`. Une première lecture consiste à suivre une mesure de pression, puis à regarder ce que les modèles prédisent pour la même section. Les angles imposés en soufflerie sont géométriques. Les angles des modèles 2D correspondent au vent local.

| Fichier | Entrée et opération physique | Résultat et utilisation |
|---|---|---|
| main.py | Orchestre l'import, les calculs, les contrôles et les tracés | Une exécution complète |
| parametres.py | Dimensions, air et demi-épaisseur du PS5 | Volume, blocage, paramètres communs |
| polaires.py | Lit les sorties XFOIL et sélectionne les distributions disponibles | Cl, Cd, Cdp, Cm et transitions sur les deux faces |
| ligne_portante.py | Ajuste la pente 2D à chaque Re entre 0 et 5 deg et résout la LLT | Rapport local entre incidence induite et géométrique |
| soufflerie.py | Corrige chaque essai, intègre les pressions et le déficit de vitesse | Efforts, moment, profils et résultats individuels |
| statistiques.py | Regroupe les essais comparables | Moyennes, écarts-types, effectifs et CSV |
| panneaux.py | Impose la tangence et la condition de Kutta | Vitesse extérieure, Cp et efforts non visqueux |
| couche_limite.py | Suit la vitesse depuis le point d'arrêt et les changements de signe de Cf | Séparation, transition attachée éventuelle et recollement |
| validation.py | Fait varier panneaux, modes et angle de projection | Contrôles numériques et sensibilité de Cdp |
| graphiques/figures.py | Superpose les résultats comparables et applique la théorie du profil mince | Figures 01 à 10, avec variantes par condition |
| lancer_xfoil.py | Prépare les entrées du solveur externe et lit sa polaire | Études complémentaires indépendantes |
| tests.py | Vérifie les effectifs et des résultats de référence | Contrôle rapide sans produire les figures |

## Slides 1 à 3 | De la soufflerie au profil 2D

**Figures 01 et 02.** Les 39 prises sont situées à 0,545 m de la base. Elles décrivent une section de l'aile. Le débit doit traverser une veine partiellement occupée par le modèle. Le blocage solide corrige la vitesse de référence avec le volume du profil. Le plateau sert séparément à modéliser l'aile par symétrie dans la correction 3D. Cette hypothèse donne un allongement équivalent de 4,8.

Le vent induit incline la direction de l'écoulement. À 10 deg géométriques, les sections voient environ 7,31 et 7,42 deg. La LLT utilise la pente des polaires XFOIL visqueuses. La comparaison entre XFOIL et les mesures corrigées dépend donc partiellement de ce modèle. À 20 deg, les croix signalent une extrapolation. La séparation peut déjà limiter la précision à 15 et 18 deg.

**Figures 03 et 04.** À 5 deg, la portance de Hess-Smith par les pressions passe de 0,630294 à 0,630547 entre 320 et 640 panneaux. Le calcul par circulation vaut 0,631983 à 320 panneaux. Le résidu de traînée diminue avec le raffinement. La comparaison avec XFOIL non visqueux à 7,42 deg complète cette vérification. XFOIL et le profil PS5 peuvent présenter de petites différences géométriques au bord de fuite.

## Slide 4 | Pression et moment

**Figures 05 et 06_Cm.** La dépression sur l'extrados apparaît en haut de l'axe Cp inversé. Chaque point représente la pression normalisée à une prise. Pour obtenir le moment, tenir compte du bras de levier par rapport au quart de corde. Les pressions proches du bord d'attaque peuvent beaucoup changer avec l'incidence.

Pour 0, 10 et 20 deg, les modèles utilisent les distributions Cp de Romain les plus proches. À faible Re, 14,627 deg effectifs sont comparés à 15 deg. Les marqueurs de transition sont interpolés sur la polaire lorsque nécessaire. À 5, 15 et 18 deg géométriques, seules les mesures et Hess-Smith sont comparés, faute de distributions visqueuses proches dans la sélection v4. La distribution moyenne est obtenue prise par prise. La moyenne des minima individuels peut différer du minimum de cette courbe.

## Slide 5 | Portance et décrochage

**Figure 06_Cl.** La théorie du profil mince donne Cl = 2 pi alpha en radians et Cm au quart de corde nul. Hess-Smith tient compte de l'épaisseur. Ces deux approches ignorent le décollement visqueux. Comparer les pentes au début puis la perte de portance à grande incidence.

| Incidence géométrique | n faible / haut Re | Cl moyen faible Re | Cl moyen haut Re |
|---|---|---|---|
| 0 deg | 11 / 11 | 0,0009 | 0,0057 |
| 5 deg | 5 / 3 | 0,3559 | 0,3675 |
| 10 deg | 11 / 11 | 0,7837 | 0,7174 |
| 15 deg | 6 / 1 | 1,0048 | 1,0316 |
| 18 deg | 1 / 1 | 1,0315 | 1,1347 |
| 20 deg | 11 / 11 | 0,4667 | 0,9822 |

Le maximum échantillonné se trouve à 18 deg pour les deux régimes. La baisse à 20 deg est plus forte à faible Re. Avec un seul essai à 18 deg et des angles espacés, la position exacte du décrochage reste indéterminée.

## Slide 6 | Couche limite

**Figures 07.** Thwaites décrit une couche limite supposée laminaire. La vitesse issue des panneaux est intégrée suivant la distance parcourue depuis le point d'arrêt. Le seuil de cisaillement nul donne la séparation hypothétique. À vitesse adimensionnelle imposée, le Reynolds disparaît du critère de séparation. Michel est évalué avant ce seuil. Aucune des 41 incidences par face et par régime ne satisfait ici ce critère avant séparation. Cela laisse ouverte la possibilité d'une transition dans la zone séparée.

À 0 deg et faible Re, XFOIL prédit Cf négatif entre x/c = 0,507 et 0,731, avec transition vers 0,717. Le retour à une valeur positive indique le recollement. À haut Re, aucune inversion comparable n'apparaît dans les données à 0 deg. Ces positions viennent du modèle. La valeur de transition à x/c = 1 correspond à une absence de transition avant le bord de fuite.

## Slide 7 | Traînée et sillage

**Figures 06_Cdp et 08.** Pour la traînée de pression, la projection combine deux contributions qui peuvent presque se compenser. Cinq moyennes de Cdp sont négatives. Examiner la sensibilité imprimée dans le terminal. À faible Re et 15 deg, un décalage diagnostique de +0,5 deg fait passer Cdp de -0,00775 à +0,00102. L'angle utilisé pour les résultats reste celui de la LLT. Le nombre de prises, la fermeture du contour et les limites de projection sont des sources possibles d'écart.

Pour chaque traversée, la vitesse extérieure est estimée à partir des points où |y| atteint au moins 0,03 m. Le déficit de quantité de mouvement donne Cd sous hypothèses de pression rétablie et d'écoulement localement 2D. Les 12 intégrales donnent 0,009326 en moyenne avec un écart-type de 0,0000874 à Re moyen 689 751. XFOIL donne 0,00775 à Re 677 000. La station de mesure et le Reynolds diffèrent. La traînée de pression mesurée à 0 deg et haut Re vaut environ 0,01273, supérieure à l'estimation totale Cobra. Leur soustraction ne fournit donc pas un frottement fiable.

## Slides 8 et 9 | Reynolds, finesse et conclusions

**Figures 09 et 10.** La finesse utilise la traînée totale. Les meilleurs points calculés sont 51,34 à 7,5 deg et 70,83 à 9,5 deg. Le sillage expérimental ne couvre que 0 deg à haut Re. La courbe de finesse reste numérique. Comme dans la version v4 de Romain, tous les calculs visqueux fixent Ncrit à 9. Cette valeur est une hypothèse de modélisation de la transition, sans mesure directe au laboratoire. La figure 10 compare les Reynolds en gardant cette hypothèse constante. Les interruptions des courbes indiquent les données absentes. Une discontinuité de calcul ne suffit pas à identifier un décrochage.

Pour conclure, distinguer la pente aux petites incidences, les effets de viscosité et la séparation. Justifier chaque modèle pour la grandeur concernée. La répétabilité des mesures ne garantit ni l'absence de biais ni la validité des modèles au-delà du décrochage.

## Lire les tableaux

Dans `resultats`, essais.csv et traversees.csv gardent les calculs individuels. coefficients.csv regroupe les charges, pressions.csv les Cp, cobra.csv les intégrales et profil_cobra.csv les vitesses normalisées à même position. Les angles sont en degrés, les vitesses en m/s, la coordonnée y du sillage en m et les coordonnées des prises en fractions de corde. Les colonnes suffixées _std contiennent l'écart-type d'échantillon. Une case vide signifie que la dispersion est indéfinie pour un essai unique. Les barres représentent un écart-type dès 1 % de la valeur absolue de la moyenne. Près de zéro, le test par multiplication évite la division et conserve les dispersions non nulles au zéro. Aucun seuil absolu supplémentaire n'a été fixé.
