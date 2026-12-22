# Suivi du projet NACA 0018

Le [guide de lecture](GUIDE.md) explique les méthodes et les résultats. Le [suivi antérieur](https://github.com/Pierre-Pol/AERO0001-Project/blob/156084bb166b4ef84ed422b403efa3d3214796a7/MODIFICATIONS.md) conserve les décisions initiales et les anciennes valeurs.

## Réalisé et vérifié

- [x] Conserver uniquement Ncrit = 9 pour les calculs visqueux. Les autres polaires restent en réserve. Aucune simulation complémentaire de sensibilité à Ncrit n’est prévue.
- [x] Filtrer les 87 essais sur les incidences géométriques 0, 5, 10, 15, 18 et 20 deg. Retenir 45 essais à faible Re, 38 à haut Re et 12 sillages. Exclure -10, -5 et 22 deg.
- [x] Harmoniser volume et panneaux selon le PS5 avec -0,3537 et -0,1015. Volume de 0,026693 m3 et blocage de 0,1454 %. Reynolds moyens de 215 947 et 677 198. Conserver les références 216 000 et 677 000.
- [x] Appliquer la LLT locale avec deux pentes, puis projeter les forces par essai. Garder les projections brutes et identifier les extrapolations à 20 deg.
- [x] Vérifier les modes impairs de 5 à 100. Conserver 30 modes. À 10 deg, le passage de 30 à 60 modes change l'angle induit de moins de 0,00001 deg.
- [x] Vérifier Hess-Smith de 40 à 640 panneaux et garder 320. Refaire le contrôle du Cp non visqueux.
- [x] Retrouver les six essais du groupe 9 à blocage historique et les résultats Hess-Smith à géométrie identique. Le nouveau profil change légèrement Cl à 5 deg et 320 panneaux, de 0,630611 à 0,630294.
- [x] Intégrer chaque sillage avant regroupement. Calculer les statistiques par prise et condition, conserver les écarts-types et appliquer le seuil graphique de 1 %.
- [x] Lire Top_Xtr et Bot_Xtr dans les polaires brutes. Calculer Cp_min sur les pressions mesurées. Supprimer l'ancien export erroné.
- [x] Garder le pas de Romain de 0,5 deg et les Cp disponibles pour les six cas initiaux. Conserver le pas historique de 0,25 deg des polaires générales.
- [x] Produire et contrôler les figures et les tableaux. Conserver les Cdp négatifs et montrer la sensibilité à la projection.

## À traiter ensemble

- [ ] Vérifier le nombre de points accepté par XFOIL visqueux et étudier la stabilité de Cl, Cd, Cm, des transitions et du frottement sur des cas choisis. Le lanceur est préparé. Aucun maillage visqueux définitif n'est validé.
- [ ] Vérifier les journaux des points manquants à Ncrit 9. À faible Re, il manque 20, 20,5, 21, 22 et 23 deg. À haut Re, il manque 0,5, 3,5, 4 et 7,5 deg. Décider des relances, par exemple 250 puis 500 itérations, sans raffinement local du pas.
- [ ] Tester le lanceur avec l’exécutable XFOIL pour les polaires et le maillage à Ncrit = 9.
- [ ] Si nécessaire, convenir d'un seuil absolu de lisibilité près de zéro pour chaque grandeur.
