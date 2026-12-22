# AERO0001 | Aérodynamique du NACA 0018

Le projet recalcule les mesures en soufflerie et les compare à la théorie du profil mince, Hess-Smith, XFOIL et aux méthodes de Thwaites et Michel. Les simulations XFOIL sont générées par ce dépôt avec la même géométrie PS5 que Hess-Smith. **Aucune polaire, distribution de pression ou sortie calculée par un autre groupe n'est requise.**

## Démarrage (Windows)

1. Cloner ou télécharger ce dépôt. Placer l'archive **originale** `students_data.zip` dans `donnees/`. Elle contient les mesures brutes de tous les groupes et reste locale, puisque le dépôt est public. Ne pas la remplacer par une archive de résultats calculés.
2. Ouvrir PowerShell dans le dossier contenant `main.py` (Python 3.10 ou plus récent).

```powershell
python -m pip install -r requirements.txt
python tests.py
python main.py
```

Le programme utilise `XFOIL/xfoil.exe` fourni dans le dépôt. On peut aussi indiquer un autre exécutable avec `--exe "C:\XFOIL\xfoil.exe"`, ou définir `XFOIL_EXE`. Sous Linux, utiliser un exécutable XFOIL 6.99 compatible avec le mode sans affichage (option `--exe` ou commande `xfoil` dans le PATH). Les calculs ont été testés avec XFOIL 6.99 compilé sous Linux; la version Windows fournie utilise le même protocole de commandes mais n'a pas été exécutée durant ce test.

## Relancer sans refaire les calculs

Un premier lancement produit les simulations, les corrections, les statistiques, les contrôles et les figures. Un second lancement réutilise automatiquement les résultats : le cache vérifie les empreintes des fichiers, de l'exécutable, des paramètres, de la géométrie, des données brutes et des codes concernés. Modifier une figure ne relance pas XFOIL. Modifier la géométrie, les paramètres XFOIL ou l'exécutable déclenche de nouvelles simulations pour les configurations concernées. Les résultats d'une tentative incomplète sont conservés avec le diagnostic; les points absents ne sont pas inventés.

```powershell
python main.py --no-show       # Sans fenêtres, mêmes sorties PNG
python main.py --force         # Recalcul volontaire de toutes les étapes
python tests.py --integration  # Contrôles sur nos résultats et les données du laboratoire
```

Pour réutiliser seulement les simulations ou une étude de convergence :

```powershell
python lancer_xfoil.py
python xfoil_convergence_viscous.py
python llt_convergence.py
```

Ces trois commandes ne nécessitent aucune donnée expérimentale. Le cache local `calculs_xfoil/` contient les tentatives (commandes, journaux, polaires, profils), les séries retenues, les détails des relances et les diagnostics. Il n'est pas versionné. `resultats/` contient les six tableaux expérimentaux, les deux tableaux de convergence XFOIL et le tableau de convergence LLT. `graphiques/` contient les 29 PNG et les manifestes d'intégrité; toutes les figures s'ouvrent directement à partir de ces PNG lors d'un lancement. Fermer les fenêtres pour terminer. La mise en forme commune suit `Code.docx` : police 15, grille, unités, légendes, marges ajustées et PNG à 300 dpi. Les dimensions et graduations sont adaptées lorsque nécessaire. Tous les PNG sont regroupés dans `graphiques/`, y compris les trois figures de convergence, et sont relus à résolution écran sans modifier les originaux. Si les caches sont supprimés, le programme recalcule tout. Il n'exécute pas de workflow GitHub Actions.

## Paramètres retenus

- NACA 0018, bord de fuite fermé (coefficient -0,3537 du PS5).
- Hess-Smith : 320 panneaux. LLT : 30 modes impairs (erreur relative inférieure à 0,001 % par rapport à 60 modes, aux deux Reynolds, à 10 degrés).
- XFOIL : 320 noeuds, Ncrit = 9 en visqueux, les deux Reynolds expérimentaux corrigés (216 000 et 677 000), alpha de 0 à 20 degrés par 0,5 degré (41 conditions). Le Reynolds est nul pour le calcul non visqueux; pas de Ncrit dans ce cas. Le maillage XFOIL non visqueux utilise aussi 320 noeuds par cohérence de discrétisation.
- 250 itérations maximum, récupération ciblée à 500 sans réduire le pas; si nécessaire `VACC=0` (paramètre de résolution numérique, ne modifie pas les équations physiques). Les lignes de la polaire acceptées par XFOIL sont seules utilisées. Une absence n'est pas assimilée à du décrochage.
- Les résultats visqueux proches du décrochage et la traînée expérimentale de pression doivent être interprétés avec prudence.

Le [guide](GUIDE.md) explique la structure, les figures et la physique. Le [suivi des modifications](MODIFICATIONS.md) résume les décisions et les limites de validation.

Les [résultats de convergence vérifiés](CONVERGENCE_XFOIL.md) détaillent le compromis retenu et les points nécessitant une discussion physique.
