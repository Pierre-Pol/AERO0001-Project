# Modifications par rapport à la version finale de Romain

Référence : `AERO0001_Final_v4.zip`. Ce document reprend uniquement les changements apportés à partir de cette version, et non l'ensemble de la démarche du projet.

## 1. Données expérimentales

- Exploitation des données des 12 groupes au lieu des seuls 6 essais de pression et de l'unique sillage du groupe 9 : 83 essais de pression et 12 traversées Cobra sont désormais traités.
- Conservation des incidences géométriques 0, 5, 10, 15, 18 et 20 deg aux deux Reynolds. Les incidences négatives et 22 deg ne sont pas utilisées.
- Calcul des coefficients pour chaque essai après correction, puis calcul de la moyenne et de l'écart-type d'échantillon. Les écarts-types sont affichés lorsqu'ils atteignent 1 % de la valeur absolue de la moyenne (ou sont non nuls si la moyenne est nulle). Une mesure unique n'a pas d'écart-type estimable.
- Passage de 6 à 12 distributions de pression Cp et représentation du sillage moyen avec les dispersions disponibles.

## 2. Géométrie

- Harmonisation du profil NACA 0018 avec le Problem Set 5 : coefficient -0,3537 au lieu de -0,3516 pour le terme en x/c au carré, avec bord de fuite fermé selon la formule du PS5.
- Utilisation de cette même géométrie pour le calcul du volume de blocage, Hess-Smith et XFOIL. La formule de correction du blocage reste celle utilisée par Romain.

## 3. Simulations XFOIL

- Automatisation des calculs non visqueux et visqueux à partir du dépôt, au lieu de lire des fichiers XFOIL déjà calculés.
- Grille commune de 0 à 20 deg par 0,5 deg : calcul non visqueux et simulations visqueuses à Re = 216 000 et 677 000, en conservant Ncrit = 9.
- Comparaison des Cp à l'incidence simulée convergée la plus proche de l'incidence effective expérimentale, sans dépasser un écart de 0,25 deg.
- Ajout de l'étude de convergence du maillage visqueux : 320 noeuds retenus, premier maillage testé présentant des écarts inférieurs à 1 % sur Cl, Cd et Cdp par rapport à 360 noeuds, aux deux Reynolds à 15 deg.
- Ajout d'une étude de convergence du solveur : plafond initial de 250 itérations, relances ciblées à 500 et VACC = 0 si nécessaire, sans réduire le pas. Sur les résultats vérifiés sous Linux, passage de 40/41 et 37/41 incidences présentes dans les anciennes polaires entre 0 et 20 deg à 41/41 pour chaque Reynolds.
- Deux nouveaux graphiques justifient le maillage et la récupération des points manquants (figures 11 et 12). Ces contrôles numériques ne garantissent pas la validité physique des résultats après décrochage.

## 4. Correction 3D

- La formulation LLT linéaire locale de Romain est conservée. La pente de portance de chaque Reynolds provient désormais des polaires XFOIL recalculées par notre dépôt.
- Ajout d'une étude de convergence du nombre de modes impairs de Fourier, avec 60 modes comme référence : à 30 modes, erreur relative inférieure à 0,001 % aux deux Reynolds à 10 deg. Le choix de 30 modes de Romain est donc conservé et justifié (figure 13).

## 5. Graphiques et organisation du code

- Représentation de l'incidence effective en fonction de l'incidence géométrique plutôt que de l'incidence induite.
- Séparation des figures regroupées de Romain en graphiques individuels, adaptation aux moyennes expérimentales et ajout de la comparaison XFOIL non visqueux au moment. Les autres représentations scientifiques de Romain sont conservées.
- Harmonisation de la présentation suivant le prompt Code (police 15, unités, grille, légendes, PNG 300 dpi), avec un total de 29 graphiques incluant les trois nouvelles figures de convergence. Les marqueurs de séparation, transition et recollement sur Cf sont conservés.
- Réorganisation des scripts Python et ajout d'un cache local : un premier lancement recalcule les résultats et les figures; les lancements suivants réutilisent les sorties valides. Une modification exclusivement graphique ne relance pas XFOIL.

La théorie du profil mince, la méthode de Hess-Smith (320 panneaux et convergence à 5 deg), la correction LLT linéaire, les méthodes de Thwaites et Michel et la méthode du déficit de quantité de mouvement du sillage existaient déjà dans la version de Romain. Elles ne constituent pas de nouvelles méthodes ajoutées au projet.

Pour les détails des résultats et les limites des méthodes, voir [GUIDE.md](GUIDE.md) et [CONVERGENCE_XFOIL.md](CONVERGENCE_XFOIL.md).
