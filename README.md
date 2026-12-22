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

Le calcul principal fonctionne sans exécutable XFOIL. Il produit six CSV dans `resultats` et 27 PNG à 300 dpi dans `graphiques`. Les anciennes figures `10_ncrit_*.png` éventuellement présentes sur le disque ne sont plus produites. Sept graphiques représentatifs restent ouverts avec une interface Matplotlib interactive. Fermer les fenêtres pour terminer. La sélection est dans `sauver()`. Les autres PNG sont disponibles dans le même dossier. Les résultats générés portant les mêmes noms sont remplacés à chaque exécution.

## Calculs XFOIL facultatifs

Le lanceur Python utilise un exécutable XFOIL externe. Dans la copie GitHub Windows, il recherche par défaut `XFOIL/xfoil.exe`. Dans le dossier privé, indiquer son emplacement avec `--exe`. Exemple de préparation de l'étude, à utiliser après choix des cas

```powershell
python lancer_xfoil.py maillage --exe "C:\XFOIL\xfoil.exe" --re 216000 --angle 5 --points 100 160 240
python lancer_xfoil.py polaire --exe "C:\XFOIL\xfoil.exe" --re 677000 --iterations 250
```

Le mode `polaire` accepte aussi `--angle` pour un point isolé, `--re 0` pour le calcul non visqueux et `--iterations 500` pour un essai complémentaire. Tous les calculs visqueux utilisent Ncrit = 9, comme dans la version v4 de Romain. Le pas de balayage reste de 0,5 deg.

Chaque tentative crée son propre dossier dans `calculs_xfoil`. Contrôler le journal, le nombre de points accepté et la polaire avant utilisation. Le programme conserve les références originales. Les commandes du solveur restent à tester avec l'exécutable local.

## Origine des données

Les calculs reprennent la version v4 de Romain, la formulation PS5 et les décisions du groupe. Les polaires aux deux Reynolds expérimentaux, les distributions de pression et les frottements proviennent de v4. Pour la figure 10, les quatre Reynolds supplémentaires utilisent les polaires brutes du dépôt initial à Ncrit = 9. Les autres valeurs de Ncrit sont conservées en réserve et ne sont requises ni par le programme ni par les tests.
