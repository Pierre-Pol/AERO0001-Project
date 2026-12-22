# Étude de convergence propre à XFOIL visqueux : maillage, tolérances sur
# les coefficients et couverture selon le plafond d'itérations. Les séries
# générées sont mises en cache et les graphiques peuvent être relus directement.
import argparse
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import cache
from lancer_xfoil import executable, identite, serie, tentative
from polaires import grille
from parametres import DOSSIER, REGIMES, PANNEAUX_XFOIL, ITER_XFOIL, ITER_RELANCE, VACC
from graphiques.figures import figure, sauver, afficher, COULEURS


# 1. Configurations de l'étude et noms des sorties
NOMBRES = (100, 160, 240, 320, 340, 350, 360)
REFERENCE = 360
ITERATIONS = (50, 100, ITER_XFOIL, ITER_RELANCE)
ALPHA_TEST = 15.0
ALPHA_VALIDATION = 16.0 # Couvre les incidences effectives expérimentales arrondies
GRANDEURS = ['Cl', 'Cd', 'Cdp', 'Cm', 'Top_Xtr', 'Bot_Xtr']
NOMS = ['11_xfoil_convergence.png', '12_xfoil_criteres.png', '13_xfoil_iterations.png']
TABLES = ['xfoil_convergence_maillage.csv', 'xfoil_convergence_criteres.csv', 'xfoil_convergence_iterations.csv']


def comparer(table, reference):
    a = table.set_index('Alpha')[GRANDEURS]
    b = reference.set_index('Alpha')[GRANDEURS]
    a, b = a.align(b, join='inner', axis=0)
    a, b = a.loc[a.index <= ALPHA_VALIDATION], b.loc[b.index <= ALPHA_VALIDATION]
    ecart = (a - b).abs()
    tolerance = pd.DataFrame(index=b.index)
    tolerance['Cl'] = np.maximum(0.005, 0.01 * b.Cl.abs())
    tolerance['Cd'] = np.maximum(0.0001, 0.01 * b.Cd.abs())
    tolerance['Cdp'] = np.maximum(0.0001, 0.01 * b.Cdp.abs())
    tolerance['Cm'] = 0.001
    tolerance['Top_Xtr'] = tolerance['Bot_Xtr'] = 0.01
    conforme = (ecart <= tolerance + 1e-10).all(axis=1)
    return len(a), int(conforme.sum()), ecart.div(tolerance).max().max(), conforme


# 2. Comparaison des maillages et du nombre de points acceptés
def calculs(exe, force=False, actifs=None):
    comparaisons, criteres, iterations = [], [], []
    for regime in REGIMES:
        re = int(float(regime))
        tables = {}
        for n in NOMBRES:
            if actifs is not None and n == PANNEAUX_XFOIL:
                table = pd.read_csv(os.path.join(actifs[re], 'polaire.csv'))
            else:
                _, table = serie(exe, re, n, profils=(n == PANNEAUX_XFOIL), force=force)
            tables[n] = table
        reference = tables[REFERENCE]
        ref = reference[reference.Alpha == ALPHA_TEST]
        for n, table in tables.items():
            ncommun, nvalides, ratio, conforme = comparer(table, reference)
            criteres.append([re, n, ncommun, nvalides, int(ALPHA_VALIDATION / 0.5) + 1, ratio])
            point = table[table.Alpha == ALPHA_TEST]
            valeurs = [point[c].item() if len(point) else np.nan for c in GRANDEURS]
            ecarts = [100 * abs(v - ref[c].item()) / abs(ref[c].item()) if len(ref) and ref[c].item() != 0 else np.nan for c, v in zip(GRANDEURS, valeurs)]
            comparaisons.append([re, n, ALPHA_TEST, *valeurs, *ecarts])
        for it in ITERATIONS:
            # Le balayage initial à 250 est déjà produit par preparer/serie.
            _, table = tentative(exe, re, PANNEAUX_XFOIL, it, vacc=VACC, profils=True,
                                force=force and it != ITER_XFOIL)
            iterations.append([re, str(it), len(table), len(grille())])
        iterations.append([re, 'Relances', len(tables[PANNEAUX_XFOIL]), len(grille())])
    maillage = pd.DataFrame(comparaisons, columns=['Re', 'N', 'Alpha', *GRANDEURS, *[c + '_erreur_pct' for c in GRANDEURS]])
    controle = pd.DataFrame(criteres, columns=['Re', 'N', 'comparables', 'conformes', 'attendus', 'ratio_max'])
    iteration = pd.DataFrame(iterations, columns=['Re', 'maximum', 'converges', 'attendus'])
    return maillage, controle, iteration


# 3. Figures de justification des choix
# La référence 360 est un maillage fin de comparaison, pas une solution exacte.
def graphes(maillage, controle, iteration):
    fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    for ax, regime in zip(axes, REGIMES):
        t = maillage[maillage.Re == int(float(regime))]
        for c, marque, couleur in [('Cl', 'o', COULEURS[0]), ('Cd', 's', '#006f52'), ('Cdp', '^', COULEURS[1])]:
            ax.plot(t.N, t[c + '_erreur_pct'], marker=marque, color=couleur, label=c)
        ax.axhline(1, ls='--', color='0.3', label='Repère 1 %')
        ax.axvline(PANNEAUX_XFOIL, ls=':', color='0.6', label='Maillage retenu')
        ax.set(title=f'Re = {regime}', xlabel='Nombre de panneaux')
        ax.grid(True, alpha=0.25)
    axes[0].set_ylabel('Écart relatif (%)')
    fig.suptitle(f'Convergence XFOIL visqueux à {ALPHA_TEST:g} deg (référence : {REFERENCE})')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=5)
    fig.tight_layout(rect=(0, 0.10, 1, 0.93))
    fig.savefig(os.path.join(DOSSIER, 'graphiques', NOMS[0]), dpi=300, bbox_inches='tight')
    plt.close(fig)

    ax = figure(f'Critères simultanés entre 0 et {ALPHA_VALIDATION:g} deg', 'Nombre de panneaux', 'Incidences conformes (%)')
    for r, couleur in zip(REGIMES, COULEURS):
        t = controle[controle.Re == int(float(r))]
        ax.plot(t.N, t.conformes / t.attendus * 100, 'o-', color=couleur, label=f'Re = {r}')
    ax.axhline(100, ls='--', color='0.3', label='Tous les critères')
    ax.axvline(PANNEAUX_XFOIL, ls=':', color='0.6', label='Choix retenu')
    ax.set_ylim(0, 105)
    sauver('12_xfoil_criteres')

    ax = figure('Convergence du solveur XFOIL', 'Plafond d’itérations puis relances', 'Nombre d’incidences convergées', (9, 6))
    positions = np.arange(len(ITERATIONS) + 1)
    for i, (r, couleur) in enumerate(zip(REGIMES, COULEURS)):
        t = iteration[iteration.Re == int(float(r))]
        barres = ax.bar(positions + (i - 0.5) * 0.36, t.converges, width=0.36, color=couleur, label=f'Re = {r}')
        ax.bar_label(barres, padding=3, fontsize=15)
    ax.axhline(len(grille()), ls='--', color='0.3', label=f'{len(grille())} points attendus')
    ax.set_xticks(positions, [str(i) for i in ITERATIONS] + ['Relances'])
    ax.set_ylim(0, len(grille()) + 5)
    sauver('13_xfoil_iterations')


# 4. Cache de l'étude et des graphes numériques
def etudier(exe, force=False, actifs=None):
    dossier = os.path.join(DOSSIER, 'resultats')
    graphiques = os.path.join(DOSSIER, 'graphiques')
    # Séparation des données et des images : retoucher les styles n'oblige pas
    # à recalculer les simulations, dont les caches restent indépendants.
    signature = cache.cle({'identite': identite(exe), 'maillages': NOMBRES, 'iterations': ITERATIONS,
                           'regimes': REGIMES, 'grille': grille().tolist(), 'alpha_validation': ALPHA_VALIDATION,
                           'sources': cache.sources(DOSSIER, ['xfoil_convergence_viscous.py', 'parametres.py'])})
    if not force and cache.lire(dossier, 'cache_convergence.json', signature):
        tables = tuple(pd.read_csv(os.path.join(dossier, nom), dtype={'maximum': str}) for nom in TABLES)
        print('Étude de convergence XFOIL en cache.')
    else:
        tables = calculs(exe, force, actifs)
        os.makedirs(dossier, exist_ok=True)
        for nom, table in zip(TABLES, tables):
            table.to_csv(os.path.join(dossier, nom), index=False)
        cache.enregistrer(dossier, 'cache_convergence.json', signature, TABLES)
    signature_figures = cache.cle({'tables': cache.sources(dossier, TABLES),
                                    'sources': cache.sources(DOSSIER, ['xfoil_convergence_viscous.py', 'graphiques/figures.py'])})
    if force or not cache.lire(graphiques, 'cache_figures_xfoil.json', signature_figures):
        graphes(*tables)
        cache.enregistrer(graphiques, 'cache_figures_xfoil.json', signature_figures, NOMS)
    else:
        print('Figures de convergence XFOIL en cache.')
    return tables

def main():
    parser = argparse.ArgumentParser(description='Étude de convergence XFOIL visqueux')
    parser.add_argument('--exe')
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--no-show', action='store_true')
    args = parser.parse_args()
    etudier(executable(args.exe), args.force)
    if not args.no_show:
        afficher(NOMS)

if __name__ == '__main__':
    main()
