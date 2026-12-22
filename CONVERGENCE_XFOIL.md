# Résultats de l'étude XFOIL visqueux

Ces valeurs proviennent de l'exécution du projet autonome avec XFOIL 6.99 compilé sous Linux (profil NACA 0018 du PS5, Ncrit = 9). Le script `xfoil_convergence_viscous.py` reproduit les tableaux et graphiques à partir du solveur; ce rapport n'est jamais utilisé comme donnée d'entrée.

## 1. Nombre de panneaux

Référence numérique : 360 noeuds. À 15 degrés, les écarts relatifs mesurés sont :

| Reynolds | Noeuds | Cl | Cd | Cdp |
| --- | ---: | ---: | ---: | ---: |
| 216 000 | 160 | 2,547 % | 3,028 % | 2,004 % |
| 216 000 | 320 | 0,308 % | 0,334 % | 0,295 % |
| 677 000 | 160 | 1,151 % | 0,689 % | 7,119 % |
| 677 000 | 320 | 0,147 % | 0,125 % | 0,662 % |

**320 est le premier maillage testé pour lequel les trois coefficients présentent simultanément un écart inférieur à 1 % aux deux Reynolds à 15 degrés.** Le Cdp à 340 noeuds au faible Reynolds dépasse à nouveau 1 %. La convergence n'est donc pas strictement monotone. Le résultat justifie un compromis de maillage à l'incidence de test, pas une preuve d'indépendance parfaite sur toute la polaire. La solution 360, comparée à elle-même, n'est pas une solution exacte.

La figure `11_xfoil_convergence.png` présente les écarts de Cl, Cd et Cdp côte à côte aux deux Reynolds; les deux lignes de repère sont le seuil de 1 % et le maillage de 320 noeuds retenu.

## 2. Convergence du solveur

À 320 noeuds, 41 incidences sont demandées par Reynolds (0, 0,5, ... 20 degrés).

| Maximum ITER | Re = 216 000 | Re = 677 000 |
| ---: | ---: | ---: |
| 250 | 41/41 | 40/41 |
| 500 | 41/41 | 40/41 |
| 500 + VACC = 0 (relances ciblées si nécessaire) | 41/41 | 41/41 |

L'incidence 0 degré au Reynolds élevé ne converge pas lors du balayage initial, même en passant le plafond à 500. Elle est récupérée par la relance avec VACC = 0. Les deux polaires expérimentales sont donc complètes (82 lignes). **L'étude ne prouve pas qu'il faut 500 itérations pour chaque incidence**, ni que ce plafond seul résout la difficulté : on conserve 250 en production et 500 comme marge de récupération. Le pas reste toujours 0,5 degré.

La figure `12_xfoil_iterations.png` présente ces trois configurations, sous forme de barres annotées. La dernière configuration est la série acceptée après relances, et non un balayage complet à VACC nul. Les autres Reynolds ont été retirés du périmètre : toute l'étude visqueuse utilise exclusivement les deux Reynolds expérimentaux.

## 3. Validité physique

Les deux séries expérimentales satisfont les contrôles de symétrie à alpha nul, de positivité de Cd et de cohérence élémentaire de la décomposition des efforts et des positions de transition. Ce ne sont pas des preuves de fidélité à la soufflerie. À 20 degrés géométriques, les mesures corrigées donnent Cl = 0,467 et 0,982 aux Reynolds faible et élevé, respectivement. Aux incidences effectives voisines (14,5 et 15,5 degrés), XFOIL prédit encore Cl = 1,118 et 1,230. Le modèle surestime donc la portance expérimentale près du décrochage; la correction LLT linéaire y est également approximative. Les comparaisons doivent conserver cet écart et le discuter.

Les résultats peuvent varier légèrement selon la compilation XFOIL. La version Windows du dépôt n'a pas été exécutée durant ce test; relancer l'étude localement permet de vérifier ses propres sorties.
