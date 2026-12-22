# Lecture uniquement de nos polaires, profils de pression et de couche limite.
# Les dossiers actifs sont sélectionnés par le lanceur selon leurs empreintes.
import os
import numpy as np
import pandas as pd
from parametres import PAS_XFOIL, ALPHA_MAX_XFOIL


# 1. Lecture des fichiers bruts écrits par XFOIL
COLONNES = ['Alpha', 'Cl', 'Cd', 'Cdp', 'Cm', 'Top_Xtr', 'Bot_Xtr']
SERIES = {}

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
    table = pd.DataFrame(lignes, columns=COLONNES, dtype=float).sort_values('Alpha')
    if not actif or table.Alpha.duplicated().any() or not np.isfinite(table.to_numpy()).all():
        raise ValueError(f'Polaire invalide dans {nom}')
    return table


def grille():
    return np.arange(0, ALPHA_MAX_XFOIL + 0.001, PAS_XFOIL)

def manquants(table, pas=PAS_XFOIL):
    return np.setdiff1d(np.arange(0, ALPHA_MAX_XFOIL + 0.001, pas), table.Alpha.round(5))


# 2. Lecture des séries générées et validées par le lanceur
def configurer(series):
    SERIES.clear()
    SERIES.update(series)

def dossier_serie(regime):
    cle = int(float(regime))
    if cle not in SERIES:
        raise RuntimeError(f'Série XFOIL {cle} non préparée. Lancer main.py ou lancer_xfoil.py.')
    return SERIES[cle]

def read_polar(regime):
    table = pd.read_csv(os.path.join(dossier_serie(regime), 'polaire.csv'))[COLONNES]
    if table.empty or table.Alpha.duplicated().any() or not np.isfinite(table.to_numpy()).all():
        raise ValueError(f'Polaire XFOIL invalide pour Re = {regime}')
    return table.sort_values('Alpha')

def read_cp(regime, angle):
    dossier = dossier_serie(regime)
    disponibles = [(float(nom[3:-4]), nom) for nom in os.listdir(dossier) if nom.startswith('cp_') and nom.endswith('.csv')]
    if not disponibles:
        raise FileNotFoundError(f'Pas de distribution Cp convergée pour Re = {regime}')
    incidence, nom = min(disponibles, key=lambda a: (abs(a[0] - angle), a[0]))
    return incidence, pd.read_csv(os.path.join(dossier, nom))

def read_bl(regime, angle=0):
    return pd.read_csv(os.path.join(dossier_serie(regime), f'bl_{angle:04.1f}.csv'))
