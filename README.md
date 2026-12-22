# AERO0001 | Aérodynamique du NACA 0018

Le projet compare les efforts de section mesurés en soufflerie aux prédictions 2D. Pour suivre le raisonnement physique et préparer les slides, lire [le guide](GUIDE.md). Les décisions et contrôles sont dans [le suivi](MODIFICATIONS.md).

## Démarrage sous Windows

Extraire l'archive privée en entier. Elle contient les données nécessaires et les figures déjà calculées. Avec la version GitHub, déposer dans `donnees` les fichiers originaux `students_data.zip` et `AERO0001_Final_v4(1).zip` ou `AERO0001_Final_v4.zip`. Les fichiers privés restent locaux. Le programme extrait uniquement les CSV de référence de Romain qui manquent.

Ouvrir PowerShell dans le dossier contenant `main.py`. Avec Python 3.10 ou plus récent, lancer

```powershell
python -m pip install -r requirements.txt
python tests.py
python main.py
```

Le calcul principal fonctionne sans exécutable XFOIL. Il produit six CSV dans `resultats` et 33 PNG à 300 dpi dans `graphiques`. Sept graphiques représentatifs restent ouverts avec une interface Matplotlib interactive. Fermer les fenêtres pour terminer. La sélection est dans `sauver()`. Les autres PNG sont disponibles dans le même dossier. Les résultats générés portant les mêmes noms sont remplacés à chaque exécution.

## Calculs XFOIL facultatifs

Le lanceur Python utilise un exécutable XFOIL externe. Dans la copie GitHub Windows, il recherche par défaut `XFOIL/xfoil.exe`. Dans le dossier privé, indiquer son emplacement avec `--exe`. Exemple de préparation de l'étude, à utiliser après choix des cas

```powershell
python lancer_xfoil.py maillage --exe "C:\XFOIL\xfoil.exe" --re 216000 --angle 5 --points 100 160 240
python lancer_xfoil.py polaire --exe "C:\XFOIL\xfoil.exe" --re 677000 --iterations 250
python lancer_xfoil.py sensibilite --exe "C:\XFOIL\xfoil.exe"
```

Le mode `polaire` accepte aussi `--angle` pour un point isolé, `--re 0` pour le calcul non visqueux et `--iterations 500` pour un essai complémentaire. Le mode `sensibilite` prépare les quatre polaires manquantes à Ncrit 11 et 13. Le mode `grille` demande les 30 combinaisons de six Reynolds et cinq Ncrit. Pas de 0,5 deg pour tout balayage. Éviter de relancer inutilement les cas disponibles.

Chaque tentative crée son propre dossier dans `calculs_xfoil`. Contrôler le journal, le nombre de points accepté et la polaire avant utilisation. Le programme ne remplace jamais les références automatiquement. Après vérification, pour ajouter une polaire expérimentale, copier son `polaire.csv` sous le nom `donnees/xfoil_polar_re_2.16e5_ncrit_11.csv` par exemple, en adaptant les deux paramètres. Réexécuter le programme principal. Les commandes du solveur restent à tester avec l'exécutable local.

## Origine des données

Les calculs reprennent la version v4 de Romain, la formulation PS5 et les décisions du groupe. Les 21 fichiers .polar correspondent aux sorties brutes du dépôt initial. Les polaires à Ncrit 5 et 7 aux Reynolds expérimentaux viennent du dépôt. Les calculs à Ncrit 9, distributions Cp et frottements aux Reynolds expérimentaux viennent de v4. Les fichiers d'entrée, les mesures et les résultats calculés sont séparés. Les anciens scripts restent accessibles dans l'historique Git.
