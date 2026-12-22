# Suivi du projet NACA 0018

Une seule version autonome des méthodes est utilisée. Les anciennes sorties calculées sont conservées dans l'historique Git, mais ne sont plus présentes ni lues dans la version active. Les mesures originales des 12 groupes sont le seul fichier de laboratoire à placer localement (`donnees/students_data.zip`).

## Démarche retenue

- [x] Tous les calculs XFOIL non visqueux et visqueux sont pilotés par Python à partir de notre géométrie PS5 fermée, sans importer une archive de résultats.
- [x] En visqueux, Ncrit = 9, uniquement les deux Reynolds expérimentaux corrigés (216 000 et 677 000) au même pas de 0,5 deg; 41 incidences de 0 à 20 deg. Aucun raffinement local du pas.
- [x] Étude indépendante du nombre de noeuds XFOIL : 100, 160, 240, 320, 340, 350, 360. À 15 deg, 320 est le premier maillage dont les écarts relatifs de Cl, Cd et Cdp par rapport à 360 sont tous sous 1 % aux deux Reynolds. Ce choix reste un compromis; l’étude à 15 deg ne garantit pas la convergence à toute incidence.
- [x] Deux figures de convergence uniquement : (1) écarts relatifs à 15 deg pour les deux Reynolds, (2) nombre de points obtenus à 250, 500 puis après relances avec VACC = 0 si nécessaire. Convergence du solveur : plafond 250, relances ciblées à 500 avec initialisation voisine et réduction de VACC jusqu'à 0 si nécessaire. Les seules lignes enregistrées dans la polaire avec PACC sont acceptées. Ne pas confondre échec numérique et décrochage.
- [x] Les 83 essais de pression (45/38, incidences 0, 5, 10, 15, 18, 20 deg) et les 12 sillages sont exploités. Les écarts-types sont calculés après traitement individuel et conservés; les barres sont masquées sous 1 %, sauf dispersion non nulle au zéro.
- [x] Géométrie et blocage harmonisés avec le PS5 (-0,3537). LLT locale avec une pente de portance ajustée pour chaque Reynolds sur nos propres polaires, projection individuelle. Étude de convergence LLT autonome avec 5, 10, 20, 30, 40 et 60 modes impairs, référence 60, deux Reynolds et seuil relatif de 0,001 % à 10 deg; figure 13. 30 modes retenus et extrapolation à grande incidence signalée.
- [x] Hess-Smith : 320 panneaux, convergence à 5 deg et comparaison avec XFOIL non visqueux sur la même géométrie. Les deux études de maillage sont distinctes.
- [x] Comparaisons Cp à l'incidence disponible la plus proche pour toutes les incidences expérimentales retenues. Thwaites représente la séparation laminaire hypothétique, Michel uniquement avant séparation.
- [x] Traînée négative mesurée conservée et sensibilité à l'angle signalée; ne pas en déduire le frottement expérimental. Les éventuels points XFOIL incohérents sont identifiés, sans inventer des valeurs.
- [x] Les résultats locaux sont mis en cache et invalidés lorsque les entrées, sorties ou codes concernés changent. La modification des graphes seuls ne relance pas une simulation valide.

## Limites à discuter dans la présentation

- Ncrit = 9 est une hypothèse, non une mesure de la turbulence; aucune étude de sensibilité Ncrit supplémentaire demandée.
- La LLT est une approximation particulièrement près du décrochage. Les 6 incidences expérimentales ne permettent pas de fixer précisément le point de décrochage.
- XFOIL ne prédit pas nécessairement correctement un écoulement fortement décollé, même si le solveur converge. Le seuil du maillage est une tolérance d'étude; les écarts résiduels et points absents sont rapportés dans les tableaux et journaux.
- La dispersion des mesures ne couvre pas tous les biais possibles. Aucun seuil absolu d'affichage des écarts-types près de zéro n'a été décidé.
- Les données brutes multi-groupes restent locales; elles ne sont pas publiées sans autorisation. L'exécutable Windows est fourni dans le dépôt, les tests de l'étude sont effectués sur XFOIL 6.99 compilé sous Linux.

## Présentation finale des figures

- [x] Conserver la correction d’incidence effective (figure 02) et les 12 distributions Cp.
- [x] Supprimer la figure 10 redondante avec 06_Cl; les deux Reynolds restent comparés dans les autres figures.
- [x] Sur Cf à 0 deg, distinguer séparation, transition et recollement par des symboles; conserver la zone d’écoulement inversé.
- [x] Harmoniser la présentation avec le prompt Code (police 15, graduations documentées, unités, grille, légendes, PNG 300 dpi et marges ajustées).
- [x] Afficher les 29 PNG au lancement normal, sans refaire les calculs en cache; conserver `--no-show`. Les trois figures de convergence restent numérotées 11 à 13 pour éviter de modifier les références du guide.
