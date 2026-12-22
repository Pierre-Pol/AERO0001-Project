# Les répétitions comparables donnent une moyenne et un écart-type d'échantillon.
# Une mesure isolée conserve sa valeur et son écart-type reste indéfini.
import os
import numpy as np
import pandas as pd
from parametres import DOSSIER, SEUIL


# 1. Calcul des statistiques par condition et position
def resumer(table, groupes, grandeurs):
    mesures = table.groupby(groupes)
    resultat = mesures[grandeurs].mean()
    resultat['n'] = mesures.size()
    for nom in grandeurs:
        resultat[nom + '_std'] = mesures[nom].std(ddof=1)
    return resultat.reset_index()

def traiter(tables):
    essais, prises, sillages, profils = tables
    coefficients = resumer(essais, ['regime', 'angle'], list(essais.columns[3:]))
    cp = resumer(prises, ['regime', 'angle', 'prise', 'x', 'y'], ['Cp'])
    cobra = resumer(sillages, ['angle'], ['u', 'Re', 'Cd'])
    profil = resumer(profils, ['y'], ['rapport'])
    return coefficients, cp, cobra, profil


# 2. Affichage uniquement, sans altérer les écarts-types enregistrés
def barres(table, nom):
    moyenne = table[nom].to_numpy()
    ecart = table[nom + '_std'].to_numpy()
    visible = np.isfinite(ecart) & (ecart > 0) & (ecart >= SEUIL * np.abs(moyenne))
    return np.where(visible, ecart, np.nan)


# 3. Un fichier par type de résultat, sans dupliquer les entrées de mesure
def enregistrer(resultats, individuels):
    dossier = os.path.join(DOSSIER, 'resultats')
    os.makedirs(dossier, exist_ok=True)
    noms = ['coefficients', 'pressions', 'cobra', 'profil_cobra', 'essais', 'traversees']
    for nom, table in zip(noms, (*resultats, individuels[0], individuels[2])):
        table.to_csv(os.path.join(dossier, nom + '.csv'), index=False, float_format='%.12g')


def lire_resultats():
    dossier = os.path.join(DOSSIER, 'resultats')
    return tuple(pd.read_csv(os.path.join(dossier, nom + '.csv'), dtype={'regime': str})
                 for nom in ('coefficients', 'pressions', 'cobra', 'profil_cobra'))
