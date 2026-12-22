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

Sur les 33 incidences de 0 à 16 degrés à chaque Reynolds, on compare simultanément Cl, Cd, Cdp, Cm et les deux positions de transition. Les tolérances, choisies pour l'étude et non imposées par le cours, sont détaillées dans GUIDE.md.

| Noeuds | Incidences conformes à Re = 216 000 | Incidences conformes à Re = 677 000 |
| ---: | ---: | ---: |
| 100 | 0/33 | 0/33 |
| 160 | 0/33 | 0/33 |
| 240 | 2/33 | 0/33 |
| 320 | 30/33 | 33/33 |
| 340 | 29/33 | 33/33 |
| 350 | 30/33 | 33/33 |
| 360 (référence) | 33/33 | 33/33 |

Le seuil simultané est exigeant : une seule grandeur hors tolérance suffit à rendre l'incidence non conforme. En particulier, 0/33 ne signifie pas que les polaires n'ont pas convergé, ni que toutes leurs grandeurs sont fausses. **320 est retenu comme compromis, pas comme preuve d'indépendance parfaite du maillage.** À faible Reynolds, les écarts résiduels près de la séparation restent à considérer. 340 et 350 n'améliorent pas la proportion de points conformes sur la plage complète. La solution 360, comparée à elle-même, n'est pas une solution exacte.

## 2. Convergence du solveur

À 320 noeuds, 41 incidences sont demandées par Reynolds (0, 0,5, ... 20 degrés).

| Maximum ITER | Re = 216 000 | Re = 677 000 |
| ---: | ---: | ---: |
| 50 | 41/41 | 40/41 |
| 100 | 41/41 | 40/41 |
| 250 | 41/41 | 40/41 |
| 500 | 41/41 | 40/41 |
| Relances ciblées (500, VACC éventuellement nul) | 41/41 | 41/41 |

L'incidence 0 degré au Reynolds élevé ne converge pas lors du balayage initial, même en passant le plafond à 500. Elle est récupérée par la relance avec VACC = 0. Les deux polaires expérimentales sont donc complètes (82 lignes). **L'étude ne prouve pas qu'il faut 500 itérations pour chaque incidence**, ni que ce plafond seul résout la difficulté : on conserve 250 en production et 500 comme marge de récupération. Le pas reste toujours 0,5 degré.

Les six Reynolds visqueux donnent 245 lignes sur 246 attendues. À Re = 150 000, 18,5 degrés reste absent, et 19 et 19,5 degrés présentent une incohérence de décomposition de la traînée (Cdp > Cd). Le diagnostic conserve ces alertes. Tous les autres Reynolds ont 41 lignes.

## 3. Validité physique

Les deux séries expérimentales satisfont les contrôles de symétrie à alpha nul, de positivité de Cd et de cohérence élémentaire de la décomposition des efforts et des positions de transition. Ce ne sont pas des preuves de fidélité à la soufflerie. À 20 degrés géométriques, les mesures corrigées donnent Cl = 0,467 et 0,982 aux Reynolds faible et élevé, respectivement. Aux incidences effectives voisines (14,5 et 15,5 degrés), XFOIL prédit encore Cl = 1,118 et 1,230. Le modèle surestime donc la portance expérimentale près du décrochage; la correction LLT linéaire y est également approximative. Les comparaisons doivent conserver cet écart et le discuter.

Les résultats peuvent varier légèrement selon la compilation XFOIL. La version Windows du dépôt n'a pas été exécutée durant ce test; relancer l'étude localement permet de vérifier ses propres sorties.
