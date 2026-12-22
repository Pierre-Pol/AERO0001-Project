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
from graphiques.figures import figure, sauver, afficher, COULEURS, DOSSIER_FIGURES


# 1. Configurations de l'étude et noms des sorties
NOMBRES = (100, 160, 240, 320, 340, 350, 360)
REFERENCE = 360
ITERATIONS = (ITER_XFOIL, ITER_RELANCE)
ALPHA_TEST = 15.0
SEUIL_MAILLAGE = 1.0 # En pourcentage, distinct du seuil statistique expérimental
GRANDEURS = ['Cl', 'Cd', 'Cdp']
ETAPES = [str(ITER_XFOIL), str(ITER_RELANCE), 'Relances']
NOMS = ['11_xfoil_convergence.png', '12_xfoil_iterations.png']
TABLES = ['xfoil_convergence_maillage.csv', 'xfoil_convergence_iterations.csv']


# 2. Comparaison des maillages et du nombre de points acceptés
def calculs(exe, force=False, actifs=None):
    comparaisons, iterations = [], []
    for regime in REGIMES:
        re = int(float(regime))
        tables = {}
        for n in NOMBRES:
            if actifs is not None and n == PANNEAUX_XFOIL:
                table = pd.read_csv(os.path.join(actifs[re], 'polaire.csv'))
            else:
                _, table = serie(exe, re, n, profils=(n == PANNEAUX_XFOIL), force=force)
            tables[n] = table
        ref = tables[REFERENCE].loc[tables[REFERENCE].Alpha == ALPHA_TEST, GRANDEURS]
        for n, table in tables.items():
            point = table.loc[table.Alpha == ALPHA_TEST, GRANDEURS]
            valeurs = [point[c].item() if len(point) else np.nan for c in GRANDEURS]
            # L'écart reste indéfini si la référence est absente ou nulle.
            ecarts = [100 * abs(v - ref[c].item()) / abs(ref[c].item()) if len(ref) and ref[c].item() != 0 else np.nan for c, v in zip(GRANDEURS, valeurs)]
            comparaisons.append([re, n, ALPHA_TEST, *valeurs, *ecarts])
        for it in ITERATIONS:
            # Deux balayages du même maillage : 250 puis 500, à VACC normal.
            _, table = tentative(exe, re, PANNEAUX_XFOIL, it, vacc=VACC, profils=True,
                                force=force and it != ITER_XFOIL)
            iterations.append([re, str(it), len(table), len(grille())])
        # La dernière barre compte la série retenue après les relances ciblées
        # à 500 et VACC=0 si nécessaire, pas un nouveau balayage complet.
        iterations.append([re, 'Relances', len(tables[PANNEAUX_XFOIL]), len(grille())])
    maillage = pd.DataFrame(comparaisons, columns=['Re', 'N', 'Alpha', *GRANDEURS, *[c + '_erreur_pct' for c in GRANDEURS]])
    iteration = pd.DataFrame(iterations, columns=['Re', 'maximum', 'converges', 'attendus'])
    return maillage, iteration


# 3. Figures de justification des choix
# La référence 360 est un maillage fin de comparaison, pas une solution exacte.
def graphes(maillage, iteration):
    fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    for ax, regime in zip(axes, REGIMES):
        t = maillage[maillage.Re == int(float(regime))]
        for c, marque, couleur, label in [('Cl', 'o', COULEURS[0], r'$C_l$'), ('Cd', 's', '#006f52', r'$C_d$'), ('Cdp', '^', COULEURS[1], r'$C_{d,p}$')]:
            ax.plot(t.N, t[c + '_erreur_pct'], marker=marque, color=couleur, label=label)
        ax.axhline(SEUIL_MAILLAGE, ls='--', color='0.3', label='Seuil de 1 %')
        ax.axvline(PANNEAUX_XFOIL, ls=':', color='0.35', label=f'{PANNEAUX_XFOIL} panneaux')
        ax.set(title=f'Re = {int(float(regime)):,}'.replace(',', ' '), xlabel='Nombre de panneaux')
        ax.tick_params(labelsize = 15)
        # Graduations choisies pour limiter la densité sur l'axe du maillage.
        ax.set_xticks([100, 160, 240, 320, 360]) # Modifier la liste pour personnaliser
        ax.grid(True, alpha=0.25)
    # Fixer la même échelle APRÈS avoir tracé les deux Reynolds, pour
    # ne couper aucun des écarts du second sous-graphe.
    ecart_max = maillage[[c + '_erreur_pct' for c in GRANDEURS]].max().max()
    axes[0].set_ylim(-0.3, max(2, 1.08 * ecart_max))
    axes[0].set_ylabel('Écart relatif (%)', fontsize = 15)
    fig.suptitle(f'Convergence du maillage à {ALPHA_TEST:g} deg - référence : {REFERENCE} panneaux', fontsize = 15)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc = 'lower center', ncol = 5, fontsize = 15)
    plt.tight_layout(rect = (0, 0.10, 1, 0.93))
    plt.savefig(os.path.join(DOSSIER_FIGURES, NOMS[0]), dpi = 300, bbox_inches = 'tight')
    plt.close(fig)

    ax = figure('Convergence du solveur XFOIL', 'Configuration du solveur', "Nombre d'incidences convergées", (9, 6))
    positions = np.arange(len(ETAPES))
    ax.set_axisbelow(True)
    for i, (r, couleur) in enumerate(zip(REGIMES, COULEURS)):
        t = iteration[iteration.Re == int(float(r))].set_index('maximum').loc[ETAPES]
        label = f'Re = {int(float(r)):,}'.replace(',', ' ')
        barres = ax.bar(positions + (i - 0.5) * 0.36, t.converges, width=0.36, color=couleur, label=label, zorder=3)
        ax.bar_label(barres, padding=4, fontsize=15, zorder=4, bbox=dict(facecolor='white', edgecolor='none', pad=0.4))
    ax.axhline(len(grille()), ls='--', color='0.3', label=f'{len(grille())} points attendus', zorder=2)
    ax.set_xticks(positions, [str(ITER_XFOIL), str(ITER_RELANCE), f'{ITER_RELANCE} + VACC = 0\n(relances ciblées)'])
    ax.set_ylim(0, len(grille()) + 6)
    sauver('12_xfoil_iterations')


# 4. Cache de l'étude et des graphes numériques
def etudier(exe, force=False, actifs=None):
    dossier = os.path.join(DOSSIER, 'resultats')
    graphiques = os.path.join(DOSSIER, 'graphiques')
    # Retirer exclusivement les anciennes sorties générées, remplacées par
    # les deux figures actuelles. Les journaux XFOIL restent disponibles.
    for chemin in (os.path.join(dossier, 'xfoil_convergence_criteres.csv'),
                   os.path.join(graphiques, '12_xfoil_criteres.png'),
                   os.path.join(graphiques, '13_xfoil_iterations.png')):
        if os.path.isfile(chemin):
            os.remove(chemin)
    # Séparation des données et des images : retoucher les styles n'oblige pas
    # à recalculer les simulations, dont les caches restent indépendants.
    signature = cache.cle({'identite': identite(exe), 'maillages': NOMBRES, 'iterations': ITERATIONS,
                           'regimes': REGIMES, 'grille': grille().tolist(), 'alpha_test': ALPHA_TEST,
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
