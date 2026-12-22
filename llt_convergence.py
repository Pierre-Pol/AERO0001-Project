# Étude de convergence de la correction 3D par la ligne portante (LLT).
# On compare l'incidence induite à la position des prises de pression pour
# différents nombres de modes impairs, aux deux Reynolds expérimentaux.
# Le résultat à 60 modes sert de référence numérique; les données et le
# graphique sont conservés dans le cache local du projet.
import argparse
import os
import numpy as np
import pandas as pd
import cache
from parametres import DOSSIER, REGIMES, MODES
from ligne_portante import lift_slope, solve_llt
from lancer_xfoil import executable, preparer
from polaires import dossier_serie
from graphiques.figures import figure, sauver, afficher, COULEURS


# 1. Configurations de l'étude
NOMBRES = (5, 10, 20, 30, 40, 60)
REFERENCE = 60
ALPHA_TEST = 10.0
SEUIL_LLT = 0.001 # Erreur relative en pourcentage
NOM_TABLE = 'llt_convergence.csv'
NOM_FIGURE = '13_llt_convergence.png'


# 2. Calcul de l'incidence induite locale et de son erreur relative
def calculer():
    lignes = []
    for regime in REGIMES:
        pente = lift_slope(regime)
        # solve_llt renvoie le rapport entre les deux incidences (sans unité).
        angles = {n: ALPHA_TEST * solve_llt(pente, n)[2] for n in NOMBRES}
        reference = angles[REFERENCE]
        if not np.isfinite(reference) or reference == 0:
            raise ValueError(f'Incidence induite de référence invalide à Re = {regime}')
        for n, angle in angles.items():
            erreur = 100 * abs(angle - reference) / abs(reference)
            lignes.append([int(float(regime)), n, pente, ALPHA_TEST, angle, reference, erreur])
    return pd.DataFrame(lignes, columns=['Re', 'N_modes', 'a0_rad', 'Alpha_deg',
                                        'Alpha_i_deg', 'Alpha_i_ref_deg', 'erreur_pct'])


# 3. Figure de convergence : erreur relative en échelle logarithmique
def graphe(table):
    ax = figure(f'Convergence LLT à {ALPHA_TEST:g} deg - référence : {REFERENCE} modes',
                'Nombre de modes impairs', r'Erreur relative sur $\alpha_i$ (%)', (9, 6))
    for regime, couleur in zip(REGIMES, COULEURS):
        t = table[(table.Re == int(float(regime))) & (table.erreur_pct > 0)]
        label = f'Re = {int(float(regime)):,}'.replace(',', ' ')
        ax.semilogy(t.N_modes, t.erreur_pct, 'o-', color=couleur, label=label)
    # L'erreur à 60 modes est nulle par définition; log(0) n'est pas tracé.
    ax.axhline(SEUIL_LLT, ls='--', color='0.3', label='Seuil de 0,001 %')
    ax.axvline(MODES, ls=':', color='0.35', label=f'{MODES} modes retenus')
    ax.set_xticks([n for n in NOMBRES if n != REFERENCE])
    ax.grid(True, which='major', alpha=0.25)
    sauver(NOM_FIGURE[:-4])


# 4. Cache du tableau et du graphique
def etudier(force=False):
    dossier = os.path.join(DOSSIER, 'resultats')
    graphiques = os.path.join(DOSSIER, 'graphiques')
    signature = cache.cle({'polaires': {r: cache.empreinte(os.path.join(dossier_serie(r), 'polaire.csv')) for r in REGIMES},
                           'sources': cache.sources(DOSSIER, ['llt_convergence.py', 'ligne_portante.py', 'polaires.py', 'parametres.py']),
                           'modes': NOMBRES, 'reference': REFERENCE, 'alpha': ALPHA_TEST})
    if not force and cache.lire(dossier, 'cache_llt.json', signature):
        table = pd.read_csv(os.path.join(dossier, NOM_TABLE))
        print('Étude de convergence LLT en cache.')
    else:
        table = calculer()
        os.makedirs(dossier, exist_ok=True)
        table.to_csv(os.path.join(dossier, NOM_TABLE), index=False)
        cache.enregistrer(dossier, 'cache_llt.json', signature, [NOM_TABLE])
        print(table[['Re', 'N_modes', 'Alpha_i_deg', 'erreur_pct']].to_string(index=False))
    signature_figure = cache.cle({'table': cache.empreinte(os.path.join(dossier, NOM_TABLE)),
                                  'sources': cache.sources(DOSSIER, ['llt_convergence.py', 'graphiques/figures.py', 'parametres.py'])})
    if force or not cache.lire(graphiques, 'cache_figures_llt.json', signature_figure):
        graphe(table)
        cache.enregistrer(graphiques, 'cache_figures_llt.json', signature_figure, [NOM_FIGURE])
    else:
        print('Figure de convergence LLT en cache.')
    return table


# 5. Exécution indépendante (sans mesures de soufflerie)
def main():
    parser = argparse.ArgumentParser(description='Convergence des modes impairs de la LLT')
    parser.add_argument('--exe', help='Chemin vers XFOIL (facultatif sous Windows)')
    parser.add_argument('--force', action='store_true', help='Recalculer l’étude LLT')
    parser.add_argument('--no-show', action='store_true', help='Enregistrer la figure sans fenêtre')
    args = parser.parse_args()
    # La pente 2D provient des polaires XFOIL du projet, réutilisées si elles
    # existent. --force recalcule ici la LLT, pas des polaires déjà valides.
    preparer(executable(args.exe))
    etudier(args.force)
    if not args.no_show:
        afficher([NOM_FIGURE])

if __name__ == '__main__':
    main()
