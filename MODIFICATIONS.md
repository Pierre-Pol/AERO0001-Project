# AERO0001 — Suivi des modifications

**Dernière mise à jour : 22 décembre 2026**

## Objectif du document

Ce document rassemble les modifications discutées, comprises et validées avec Pierre-Pol. Il sera complété progressivement, à mesure que les différentes parties du projet seront étudiées. Les décisions finales remplacent les suggestions antérieures : ne pas ajouter de corrections non validées.

Il ne s'agit pas d'une liste de toutes les erreurs potentielles du projet : seuls les points déjà discutés sont repris ici.

**État actuel :** les modifications ci-dessous sont à réaliser ou à vérifier. Aucun script Python ni résultat existant n'est modifié par la création de ce document.

## 1. Exploitation des données expérimentales dans le cadre du projet (0° à 20°)

**Statut :** décision retenue, à implémenter.

**Fichiers concernés :** `codes/01_extract_wind_tunnel.py`, données expérimentales et scripts qui exploitent les résultats.

### Situation actuelle

Le code exploite principalement les mesures de notre groupe (groupe 9) :

- 6 essais de pression : 0°, 10° et 20° pour les deux régimes de Reynolds.
- 1 profil de vitesse dans le sillage : 0° et haut Reynolds.

Le fichier commun `students_data.zip` contient les mesures des 12 groupes, soit 87 essais de pression et 12 profils de vitesse dans le sillage. **Décision finale :** retenir les 83 essais de pression compris entre 0° et 20° (inclus), ainsi que les 12 profils de sillage à 0°.

### Modification à effectuer

- Utiliser toutes les mesures disponibles dans la plage d'incidence géométrique de 0° à 20° inclus : 83 essais de pression (45 à faible Reynolds et 38 à haut Reynolds) et 12 profils de sillage.
- Exclure les deux essais à 22°, hors du cadre retenu pour le projet, et les deux essais à −5° et −10° : une vérification expérimentale supplémentaire de la symétrie du NACA 0018 n'est pas nécessaire pour nos objectifs. Conserver ces fichiers bruts, sans les intégrer aux statistiques ni aux graphes du projet.
- Traiter tous les groupes de manière identique, sans donner un statut particulier à notre groupe.
- Calculer les paramètres et appliquer les corrections appropriées **pour chaque essai individuellement**, avant de calculer les moyennes.
- Conserver les données brutes et les résultats individuels.
- Regrouper ensuite les mesures par incidence géométrique nominale et par régime de Reynolds comparable.
- Ne pas inventer de mesures aux angles manquants.

### Nombre de mesures de pression retenues

| Incidence géométrique | Faible Reynolds | Haut Reynolds |
|---:|---:|---:|
| 0° | 11 | 11 |
| 5° | 5 | 3 |
| 10° | 11 | 11 |
| 15° | 6 | 1 |
| 18° | 1 | 1 |
| 20° | 11 | 11 |
| **Total** | **45** | **38** |

### Intérêt pour le projet

| Résultat | Apport des données supplémentaires |
|---|---|
| Distribution de pression, Cp(x/c) | Comparaison à davantage d'incidences. |
| Coefficient de portance, Cl | Meilleure caractérisation de la pente de portance et de la région du décrochage. |
| Coefficient de moment, Cm | Courbes plus complètes. |
| Coefficient de traînée de pression, CDp | Courbes plus complètes et meilleure étude de la région du décrochage. |
| Sillage et traînée totale, CD | 12 profils au lieu d'un seul, mais toujours uniquement à 0°. |
| Influence du Reynolds | Comparaisons expérimentales plus complètes aux deux régimes. |

Les données supplémentaires ne fournissent pas de mesure directe du point de transition ni une courbe expérimentale complète de la traînée totale ou de la finesse totale en fonction de l'incidence.

## 2. Traitement statistique et représentation graphique

**Statut :** décision retenue, à implémenter.

**Fichiers concernés :** nouveau script `mean_and_std.py` (emplacement dans `codes/` proposé), fichiers de résultats et scripts de graphiques.

### Organisation retenue

1. Données brutes des 12 groupes : sélectionner les essais de pression de 0° à 20° inclus et les 12 sillages à 0°.
2. Traitement physique individuel : correction de solid blockage, calcul du Reynolds, Cp, coefficients, incidence effective et autres corrections pertinentes.
3. Calcul des statistiques par `mean_and_std.py`.
4. Enregistrement dans un fichier CSV des résultats statistiques.
5. Génération des graphiques.

Le script statistique doit calculer et conserver :

- la moyenne ;
- l'écart-type expérimental entre les essais répétés (écart-type d'échantillon, ddof = 1) ;
- le nombre de mesures.

Pour les distributions de pression, les statistiques peuvent être calculées point par point aux prises de pression correspondantes.

### Affichage des barres d'erreur

Les valeurs centrales représentent les moyennes et les barres représentent la moyenne ± un écart-type, et non un intervalle de confiance.

Critère retenu pour la représentation :

| Situation | Affichage |
|---|---|
| Écart-type relatif inférieur à 1 % | Moyenne seule. |
| Écart-type relatif supérieur ou égal à 1 % | Moyenne avec barres d'erreur, sauf dispersion absolue négligeable selon le critère à définir. |
| Une seule mesure | Valeur mesurée sans barre d'erreur : écart-type non défini. |

L'écart-type relatif est calculé par 100 × s / abs(moyenne).

**Attention :** près de zéro (par exemple Cl à incidence nulle ou certains Cm), l'écart-type relatif peut être artificiellement très élevé. Un critère de dispersion absolue, adapté à chaque grandeur, reste à définir avant d'appliquer le seuil aux graphiques. Il ne faut pas diviser par zéro.

Les écarts-types doivent être conservés dans les résultats, même lorsqu'ils ne sont pas représentés. La décision d'affichage appartient aux scripts de graphiques et non au script de calcul statistique. Le critère d'affichage sera précisé dans la présentation ou dans les slides de réserve.

Une faible dispersion entre essais témoigne de leur répétabilité ; elle ne garantit pas l'absence d'erreurs systématiques.

## 3. Paramètres des simulations XFOIL

**Statut :** décisions retenues ; conserver le pas de Romain.

**Fichiers concernés :** `XFOIL/automatedBatchXFoil.py` et `codes/00_run_xfoil_exp_match.py`.

### Situation actuelle

| Paramètre | Étude paramétrique générale | Simulations adaptées à l'expérience |
|---|---|---|
| Reynolds | 150k, 300k, 450k, 600k | 216k, 677k |
| Ncrit | 5, 7, 9, 11, 13 | 5, 7, 9 pour les polaires |
| Intervalle d'incidence | 0° à 25° | 0° à 25° |
| Pas d'incidence | 0,25° | 0,5° |
| Nombre maximal d'itérations (polaires) | 250 | 250 |

### Paramètres retenus

| Paramètre | Décision |
|---|---|
| Reynolds | Conserver les 6 valeurs déjà présentes : 150k, 216k, 300k, 450k, 600k et 677k. |
| Ncrit | Utiliser 5, 7, 9, 11, 13 pour les 6 Reynolds lors de l'étude des polaires. |
| Incidence | Conserver l'intervalle de 0° à 25°. |
| Pas nominal | Conserver 0,5° pour les polaires de Romain ; ne pas réduire localement le pas. Ne pas régénérer les polaires existantes uniquement pour harmoniser leur pas. |
| Nombre maximal d'itérations | Conserver 250 pour la première tentative de chaque point. |
| Simulation non visqueuse | Conserver une configuration. |

Une polaire de 0° à 25° au pas de 0,5° comporte 51 incidences demandées, hors tentatives supplémentaires. Les polaires générales déjà disponibles à 0,25° peuvent rester telles quelles.

Il est inutile d'étendre les polaires XFOIL aux incidences négatives, compte tenu de la symétrie du NACA 0018 et du choix d'exclure les mesures aux incidences négatives. La plage numérique de 0° à 25° reste inchangée.

### Correspondance avec les Reynolds de la soufflerie

Les Reynolds utilisés pour comparer XFOIL et les mesures sont les Reynolds corrigés du solid blockage.

| Régime | Vitesse moyenne mesurée (essais retenus, 12 groupes) | Reynolds moyen corrigé estimé | Valeur déjà utilisée dans XFOIL |
|---|---:|---:|---:|
| Faible | 7,080 m/s | 215 951 | 216 000 |
| Haut | 22,203 m/s | 677 208 | 677 000 |

Les nombres de Reynolds actuels sont donc bien choisis ; il ne s'agit pas d'une erreur à corriger. Les moyennes ci-dessus correspondent aux 83 essais de pression retenus et aux constantes d'air utilisées dans le code actuel ; le Reynolds de référence des mesures de sillage est légèrement différent (proche de 690k).

### Justification de Ncrit

Le cours explique les phénomènes de transition et l'influence des perturbations extérieures (chapitre 8, slides 38, 40, 41 et 42), mais ne demande pas de déterminer Ncrit. L'énoncé ne fournit pas non plus de valeur précise.

La section TS2 de la soufflerie de l'ULiège est annoncée avec une intensité de turbulence inférieure à 1 %. Cette borne ne permet pas de déduire une valeur unique de Ncrit.

La documentation XFOIL indique, à titre indicatif :

| Conditions | Ncrit |
|---|---:|
| Soufflerie perturbée | 4–8 |
| Soufflerie standard | 9 |
| Soufflerie propre | 10–12 |
| Motoplaneur | 11–13 |
| Planeur | 12–14 |

On conserve donc les valeurs 5, 7, 9, 11 et 13 pour mener une **étude de sensibilité**, et non pour rechercher obligatoirement une valeur calibrée de Ncrit. Les comparaisons avec l'expérience pourront indiquer quelles valeurs sont les plus représentatives, sans prétendre mesurer directement la turbulence ou déterminer un Ncrit unique.

Sources : [documentation officielle XFOIL](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) et [description officielle de la soufflerie ULiège](https://www.aea.uliege.be/cms/c_5209521/en/windtunnellab-description).

### Changements concrets dans `00_run_xfoil_exp_match.py`

Pour les polaires, remplacer :

```python
for nc in [5.0, 7.0, 9.0]:
```

par :

```python
for nc in [5.0, 7.0, 9.0, 11.0, 13.0]:
```

Conserver la commande XFOIL de Romain :

```text
ASeq 0 25 0.5
```

Ne pas imposer un pas de 0,25°, ni effectuer un raffinement local du pas.

Conserver les deux scripts séparés : il n'est pas nécessaire de fusionner la simulation paramétrique générale et celle adaptée à l'expérience.

## 4. Gestion des échecs de convergence XFOIL

**Statut :** à implémenter et à tester.

### Situation actuelle

XFOIL effectue déjà des itérations de convergence pour chaque incidence du balayage. En revanche, les scripts Python ne prévoient pas de nouvelles tentatives ciblées lorsque des points sont absents des polaires.

Exemples confirmés dans les fichiers de résultats actuels (Ncrit = 9, pas de 0,5°) :

| Reynolds | Points attendus | Points disponibles | Incidences manquantes |
|---:|---:|---:|---|
| 216 000 | 51 | 46 | 20°, 20,5°, 21°, 22°, 23° |
| 677 000 | 51 | 47 | 0,5°, 3,5°, 4°, 7,5° |

Ces absences suggèrent des échecs numériques, mais il faut consulter les messages du solveur pour distinguer une non-convergence d'un dépassement du temps maximal d'exécution ou d'un autre problème.

### Procédure retenue

| Tentative | Pas d'approche | Maximum d'itérations |
|---|---:|---:|
| 1 — Calcul initial | 0,5° | 250 |
| 2 — Nouvelle tentative | 0,5° | 500 |

Repartir si possible d'une solution voisine convergée, sans modifier le pas de 0,5°. Réinitialiser la couche limite si nécessaire. Aucune réduction locale du pas ni simulation intermédiaire à pas plus fin n'est retenue.

Si l'échec persiste, signaler le point comme non convergé et ne pas inventer de résultat. Conserver les messages d'exécution, les erreurs, les tentatives et les points manquants. Cette limite est un choix pragmatique, pas une exigence de XFOIL.

### Justification

- À faible incidence, un point manquant mérite d'être investigué en priorité.
- À proximité ou après le décrochage, la séparation importante et l'instationnarité peuvent dépasser les hypothèses du modèle XFOIL.
- Une convergence numérique est nécessaire mais ne garantit pas la fiabilité physique.
- Une absence de convergence ne permet pas, à elle seule, de localiser le décrochage.

Les nouvelles tentatives n'ont pas encore été testées avec l'exécutable XFOIL : leur efficacité reste à vérifier.

## 5. Correction de la colonne Cp_min

**Statut :** erreur confirmée, à corriger.

**Fichier concerné :** `XFOIL/automatedBatchXFoil.py`, fonction `parse_polar_to_csv`.

### Situation actuelle

Les fichiers .polar XFOIL contiennent les colonnes :

| Index Python | Colonne | Signification |
|---:|---|---|
| 0 | alpha | Incidence |
| 1 | CL | Portance |
| 2 | CD | Traînée totale |
| 3 | CDp | Traînée de pression |
| 4 | CM | Moment |
| 5 | Top_Xtr | Position de transition sur l'extrados (x/c) |
| 6 | Bot_Xtr | Position de transition sur l'intrados (x/c) |

Le code actuel enregistre :

```python
'Cp_min': float(parts[5])
```

Par exemple, pour Re = 300 000, Ncrit = 9 et alpha = 0°, la valeur 0,6801 correspond à une transition à 68,01 % de la corde, pas à un coefficient de pression minimal.

### Modification à effectuer

Remplacer cette ligne par :

```python
'Top_Xtr': float(parts[5]),
'Bot_Xtr': float(parts[6])
```

Vérifier que la ligne comporte bien au moins 7 colonnes avant de lire les résultats. Mettre à jour les éventuels scripts consommateurs de la colonne et régénérer les CSV concernés. Le véritable Cp minimal, s'il est nécessaire, doit provenir d'une distribution de Cp ou d'une sortie XFOIL configurée pour cette grandeur.

**Implication :** erreur d'extraction des résultats, et non erreur dans les calculs XFOIL eux-mêmes.

## 6. Comparaison XFOIL – soufflerie et validation numérique

**Statut :** à réaliser.

**Fichiers concernés :** `codes/00_run_xfoil_exp_match.py` et scripts de comparaison/graphes.

### Cohérence de la géométrie NACA 0018 pour le calcul du volume

**Statut :** à modifier sous l'hypothèse d'un bord de fuite fermé.

**Fichiers concernés :** `codes/01_extract_wind_tunnel.py` (volume du profil pour le solid blockage), `codes/panel.py` (géométrie Hess–Smith).

| Modèle | Coefficient du terme (x/c)^2 |
|---|---:|
| Formulation NACA classique | −0,3516 |
| Formulation de l'énoncé de la séance pratique 5 | −0,3537 |
| Méthode de panneaux actuelle | −0,3537 |
| Calcul actuel du volume | −0,3516 |

Le coefficient −0,3537 vient directement de l'énoncé de la séance pratique 5 (`5_261103_164040(1).pdf`). Il ferme exactement le bord de fuite, contrairement à la formulation NACA classique.

**Modification retenue :** conserver −0,3537 dans Hess–Smith et remplacer −0,3516 par −0,3537 dans le calcul du volume, sous l'hypothèse que l'aile expérimentale est modélisée avec un bord de fuite fermé. Si la géométrie réelle du bord de fuite est connue, vérifier cette hypothèse.

| Grandeur | −0,3516 | −0,3537 |
|---|---:|---:|
| Épaisseur au bord de fuite | 1,701 mm | 0 mm |
| Volume de l'aile | 0,026969 m³ | 0,026693 m³ |
| Correction de solid blockage | 0,1469 % | 0,1454 % |

La variation du volume est d'environ 1 %, mais son effet sur la vitesse corrigée et le Reynolds est négligeable (environ 0,0015 % en relatif). Cette modification vise donc avant tout la cohérence géométrique des calculs, et non la correction d'une erreur physique importante.

### Validation des corrections expérimentales et sélection des résultats XFOIL

**Statut :** à vérifier puis à implémenter.

**Fichiers concernés :** `codes/01_extract_wind_tunnel.py` (corrections expérimentales), `codes/00_run_xfoil_exp_match.py` (simulations XFOIL) et scripts de comparaison.

Il faut distinguer deux corrections, qui n'agissent pas sur le même paramètre.

| Correction | Paramètre affecté | Situation actuelle |
|---|---|---|
| Solid blockage | Vitesse et Reynolds corrigés | Les valeurs nominales 216k et 677k sont cohérentes avec les mesures corrigées. |
| Effets 3D (downwash) | Incidence effective et projection des forces | La démarche doit encore être validée avant de fixer les incidences utilisées dans XFOIL. |

**Remarque de Romain :** le problème concerne la correction tridimensionnelle, et non le calcul des Reynolds corrigés. Vérifier notamment le calcul de l'incidence induite avec la théorie de la ligne portante, la distinction entre portance locale et globale, et la projection des forces selon la direction de l'écoulement effectif. Certaines corrections ont déjà été partiellement introduites ; la formulation définitive reste à valider.

La relation à utiliser pour comparer les résultats 2D est :

```text
alpha_eff = alpha_geom - alpha_i
```

Lors du laboratoire, l'assistant a donné l'exemple d'une incidence géométrique de 20° correspondant à une incidence corrigée de 14,8°. C'est un repère utile pour la vérification, mais pas une valeur à imposer à tous les essais.

Actuellement, les valeurs 216k et 677k ainsi que plusieurs incidences effectives (7,66°, 16,78° et 6,90°) sont fixées manuellement dans le script XFOIL. Réintégrer les données retenues des 12 groupes (0° à 20°) et modifier la correction 3D peut faire évoluer les incidences et les Reynolds de référence.

**Ordre des modifications à respecter :**

1. Vérifier la formulation des corrections expérimentales, en particulier la correction 3D relevée par Romain.
2. Appliquer les corrections individuellement aux essais et calculer les statistiques par régime et incidence nominale.
3. Enregistrer les Reynolds corrigés de référence et les incidences effectives dans les fichiers de résultats expérimentaux, en conservant également les incidences géométriques.
4. Utiliser ces valeurs dans les comparaisons, en sélectionnant les distributions de pression XFOIL déjà disponibles les plus proches des incidences effectives expérimentales.
5. Conserver les légendes de Romain qui indiquent les incidences réellement comparées.

Il n'est pas nécessaire de régénérer des distributions de pression à l'incidence effective exacte uniquement pour supprimer un petit écart d'incidence. La correction 3D doit être cohérente avant les comparaisons. Il ne faut pas sélectionner automatiquement une correction simplement parce qu'elle reproduit mieux les courbes XFOIL.

### Incidences expérimentales — décision finale du 22 décembre 2026

**Statut :** méthode de Romain conservée ; aucune modification demandée sur le choix du pas, la sélection des Cp ou les légendes.

- Conserver les polaires de Romain de 0° à 25° au pas de 0,5°, sans réduction locale du pas pour la convergence ni pour affiner les résultats.
- Les points expérimentaux restent aux incidences réellement disponibles, corrigées en incidences effectives pour la comparaison 2D.
- Pour comparer les distributions de Cp, sélectionner le fichier de distribution **déjà disponible** à l'incidence la plus proche de l'incidence effective, comme dans `read_cp()` de Romain. Une ligne de polaire à un angle donné ne garantit pas l'existence d'un fichier Cp à cet angle.
- Conserver les légendes actuelles indiquant les incidences effectivement comparées. Ne pas interpoler les mesures pour créer de nouveaux points expérimentaux.

| Reynolds | Incidence effective v4 | Incidence Cp XFOIL disponible | Écart |
|---|---:|---:|---:|
| Faible | 7,313° | 7,31° | 0,003° |
| Haut | 7,418° | 7,42° | 0,002° |
| Faible | 14,627° | 15° | 0,373° |
| Haut | 14,836° | 15° | 0,164° |

À faible Reynolds, 14,5° serait plus proche de 14,627°, mais le fichier Cp à 14,5° n'est pas disponible dans v4. Garder 15° : la comparaison à 20° géométriques est déjà qualitative, compte tenu des limites de la LLT lorsque l'écoulement est séparé. Il n'est pas demandé de relancer XFOIL pour obtenir une incidence exacte.

### Validation numérique : état après réception des codes de Romain (AERO0001_Final_v4.zip)

L'archive de Romain est une version de travail distincte du code GitHub initial ; les éléments ci-dessous ont été vérifiés dans cette archive sans la fusionner dans le dépôt.

| Vérification | État dans la version de Romain |
|---|---|
| Convergence Hess–Smith | Réalisée à 5°, avec 40, 80, 160, 320 et 640 panneaux. Le choix de 320 est justifié à partir des deux calculs de Cl (intégration de Cp et Kutta–Joukowski). |
| Hess–Smith / XFOIL non visqueux | Comparaison de Cp à 7,42°, Hess–Smith (320 panneaux) et XFOIL (160 nœuds). |
| Convergence XFOIL visqueux | À vérifier : les scripts de Romain lisent des CSV de simulations déjà calculées, sans effectuer de nouvelles simulations XFOIL. |
| Convergence du nombre de modes LLT | Vérifiée indépendamment dans le cadre de nos discussions, à documenter et éventuellement à reproduire dans un script de réserve. |

La version de Romain applique déjà sa proposition de correction 3D : calcul de l'incidence induite avec la LLT avant projection des forces mesurées suivant l'incidence effective. Elle utilise une pente de portance 2D déterminée séparément pour les deux Reynolds, conserve également les coefficients projetés selon l'incidence géométrique et signale les résultats à 20° comme extrapolation de la LLT. Conserver cette distinction et vérifier son intégration dans la version finale ; les limitations après le décrochage restent présentes.

#### Convergence en nombre de modes impairs de Fourier dans la LLT

Le chapitre 6 (slide 55) présente un système de N équations à N inconnues, sans imposer N = 30. Les modèles linéaires utilisés dans le projet et dans la proposition de Romain requièrent tous deux une troncature de la série de Fourier.

Nous avons recalculé le tableau suivant en reprenant la formulation de `lifting_line.py` de la version de Romain, notamment les pentes de portance ajustées séparément aux deux Reynolds entre 0° et 5° (Ncrit = 9). Il s'agit de l'incidence induite **à la position des prises de pression**, pour une incidence géométrique de 10°.

| Nombre de modes impairs | Alpha_i, Re = 216k (°) | Alpha_i, Re = 677k (°) |
|---:|---:|---:|
| 5 | 2,693772 | 2,589641 |
| 10 | 2,686149 | 2,581766 |
| 20 | 2,686598 | 2,582229 |
| 30 | 2,686575 | 2,582205 |
| 40 | 2,686571 | 2,582201 |
| 60 | 2,686573 | 2,582203 |
| 100 | 2,686573 | 2,582203 |

La convergence numérique est déjà très bonne à 10 modes ; 30 modes sont donc largement suffisants pour cette correction locale dans le modèle LLT utilisé. L'incidence effective converge également, puisqu'elle est égale à l'incidence géométrique moins l'incidence induite.

Cette vérification ne démontre pas la validité physique de la LLT linéaire en écoulement décollé. Conserver le tableau dans les slides de réserve plutôt que modifier le nombre de modes sans nécessité.

#### Convergence en nombre de panneaux de XFOIL visqueux

Les deux méthodes non visqueuses, Hess–Smith et XFOIL non visqueux, donnent des distributions de pression proches dans les cas comparés. Cela fournit une bonne validation pratique de la résolution non visqueuse de XFOIL, mais pas une étude de convergence propre à ce dernier.

Pour XFOIL visqueux, le maillage influence aussi les grandeurs de couche limite (Cf, positions de transition et de séparation, bulles laminaires) et la traînée. La comparaison non visqueuse ne prouve donc pas leur convergence.

Les scripts initiaux utilisent la commande `PANE` sans fixer explicitement le nombre de points dans `PPAR`. La valeur par défaut attendue est 160 points ; vérifier la valeur réellement utilisée lors de l'exécution.

**Modification à effectuer :** tester par exemple 80, 100, 160, 240 et 320 points de discrétisation sur quelques configurations représentatives, en conservant les mêmes Reynolds, Ncrit, incidences et autres paramètres. Comparer Cl, Cd, Cm et les positions de transition ; examiner également Cf ou les bulles de séparation si pertinent.

Si les résultats restent suffisamment proches entre 160, 240 et 320 points, conserver les 160 points par défaut. Dans le cas contraire, adapter le maillage et régénérer les simulations concernées. Il est essentiel de tester des nombres de points supérieurs à 160, et pas uniquement des nombres inférieurs.

Cette étude est complémentaire à la gestion des échecs de convergence des itérations de XFOIL ; elle n'a pas encore été exécutée. Elle pourra être placée en réserve.

## 7. Liste de suivi

- [ ] Intégrer les 83 mesures de pression de 0° à 20° inclus et les 12 sillages à 0° des 12 groupes ; exclure les mesures à −10°, −5° et 22° de l'analyse.
- [ ] Uniformiser le coefficient de géométrie NACA pour le volume (−0,3537 selon la séance pratique 5, sous hypothèse de bord de fuite fermé).
- [ ] Appliquer les corrections et calculer les coefficients individuellement.
- [ ] Ajouter le calcul des moyennes, écarts-types et effectifs dans un module statistique séparé.
- [ ] Définir les critères absolus d'affichage des barres d'erreur près de zéro, puis adapter les graphiques.
- [ ] Compléter les valeurs de Ncrit aux Reynolds expérimentaux pour les polaires.
- [x] Décision validée : conserver le pas de 0,5° de Romain sans réduction locale (aucune modification).
- [ ] Ajouter la gestion automatique des tentatives de convergence et des messages du solveur.
- [ ] Tester les nouvelles tentatives sur les points manquants.
- [ ] Corriger l'extraction de Top_Xtr et Bot_Xtr.
- [ ] Valider la correction 3D (incidence induite, portance locale/globale et projection des forces).
- [ ] Utiliser les Reynolds corrigés de référence et les incidences effectives du traitement expérimental dans les comparaisons XFOIL, en conservant la sélection des fichiers Cp disponibles les plus proches.
- [x] Décision validée : conserver la sélection du Cp existant à l'incidence la plus proche et les légendes de Romain (aucune modification).
- [x] Vérifier la convergence de Hess–Smith et comparer à XFOIL non visqueux (archive de Romain v4, à intégrer dans la version finale).
- [x] Vérifier numériquement le nombre de modes de Fourier de la LLT (calcul indépendant documenté ci-dessus ; garder le tableau en réserve).
- [ ] Vérifier la convergence en nombre de points dans XFOIL visqueux.
- [ ] Régénérer les résultats concernés et contrôler les graphiques après implémentation.

*Document évolutif. Les autres corrections seront ajoutées au fur et à mesure des points discutés et validés.*
