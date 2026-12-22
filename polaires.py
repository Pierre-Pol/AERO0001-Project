# Les polaires donnent les coefficients intégrés et les positions de transition.
# Les distributions de pression sont lues séparément à leur incidence réelle.
import glob
import os
import zipfile
import numpy as np
import pandas as pd
from parametres import DATA, REGIMES, NCRIT


# 1. Import des résultats de Romain si le dossier provient de GitHub
def importer_v4():
    for nom in sorted(glob.glob(os.path.join(DATA, 'AERO0001_Final_v4*.zip'))):
        with zipfile.ZipFile(nom) as archive:
            for chemin in archive.namelist():
                if '/data/xfoil_exp_match/' in chemin and chemin.endswith('.csv'):
                    if '_ncrit_' in chemin and f'_ncrit_{NCRIT}.' not in chemin and f'_ncrit_{NCRIT}_' not in chemin:
                        continue
                    cible = os.path.join(DATA, os.path.basename(chemin))
                    if not os.path.exists(cible):
                        with open(cible, 'wb') as fichier:
                            fichier.write(archive.read(chemin))


# 2. Lecture des sorties brutes XFOIL sans confondre transition et Cp minimal
COLONNES = ['Alpha', 'Cl', 'Cd', 'Cdp', 'Cm', 'Top_Xtr', 'Bot_Xtr']

def lire_brut(nom):
    lignes = []
    actif = False
    with open(nom, encoding='utf-8-sig') as fichier:
        for ligne in fichier:
            champs = ligne.split()
            if champs[:7] == ['alpha', 'CL', 'CD', 'CDp', 'CM', 'Top_Xtr', 'Bot_Xtr']:
                actif = True
            elif actif and champs and not champs[0].startswith('---'):
                if len(champs) < 7:
                    raise ValueError(f'Ligne incomplète dans {nom}')
                lignes.append([float(valeur) for valeur in champs[:7]])
    if not lignes:
        raise ValueError(f'Polaire vide ou en-tête inconnu dans {nom}')
    return pd.DataFrame(lignes, columns=COLONNES).sort_values('Alpha')

def read_polar(regime):
    if regime in REGIMES:
        nom = os.path.join(DATA, f'xfoil_polar_re_{regime}_ncrit_{NCRIT}.csv')
        if not os.path.isfile(nom):
            raise FileNotFoundError(f'{nom} absent. Placer aussi le ZIP de Romain dans donnees.')
        table = pd.read_csv(nom)[COLONNES].sort_values('Alpha')
    else:
        nom = 'naca0018_inv.polar' if not regime else f'naca0018_re_{float(regime):.1e}_ncrit_{NCRIT:.1f}.polar'
        table = lire_brut(os.path.join(DATA, nom))
    if table.empty or table.Alpha.duplicated().any() or not np.isfinite(table).all().all():
        raise ValueError(f'Polaire invalide dans {nom}')
    return table


# 3. Distribution existante la plus proche et inventaire des angles absents
def read_cp(regime, angle):
    fichiers = sorted(glob.glob(os.path.join(DATA, f'xfoil_cp_re_{regime}_ncrit_{NCRIT}_*.csv')))
    if not fichiers:
        raise FileNotFoundError(f'Distributions Cp absentes pour Re = {regime}')
    angles = [float(os.path.splitext(nom)[0].split('_')[-1]) for nom in fichiers]
    i = np.argmin(np.abs(np.array(angles) - angle))
    return angles[i], pd.read_csv(fichiers[i])

def manquants(table, pas=0.5):
    return np.setdiff1d(np.arange(0, 25.001, pas), table.Alpha.round(5))
