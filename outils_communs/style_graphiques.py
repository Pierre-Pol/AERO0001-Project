# Style Matplotlib commun aux figures : police 15, PNG à 300 dpi et affichage
# sans réexécuter les calculs qui ont produit les images.
import os
from functools import lru_cache
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from outils_communs.parametres import DOSSIER, REGIMES
from etape_02_approche_theorique_numerique.c_xfoil import read_polar, grille
from etape_02_approche_theorique_numerique.b_hess_smith import panel_geometry, solve_panel
from etape_02_approche_theorique_numerique.a_profil_mince import portance, moment
from etape_01_approche_experimentale.d_statistiques import barres


# 1. Présentation commune et sauvegarde dans graphes/
COULEURS = ['#006ea6', '#c24a16']
DOSSIER_FIGURES = os.path.join(DOSSIER, 'graphes')
plt.rcParams.update({'font.size': 15, 'axes.titlesize': 15, 'figure.titlesize': 15, 'legend.fontsize': 15, 'axes.labelsize': 15, 'xtick.labelsize': 15, 'ytick.labelsize': 15})

def figure(titre, x, y, taille = (8, 6)):
    plt.figure(figsize = taille)
    plt.xticks(fontsize = 15) # [0, 5, 10, 15, 20], fontsize = 15
    plt.yticks(fontsize = 15) # [0, 0.5, 1], fontsize = 15
    plt.xlabel(x, fontsize = 15)
    plt.ylabel(y, fontsize = 15)
    plt.title(titre, fontsize = 15)
    plt.grid(True, alpha = 0.25)
    return plt.gca()

def sauver(nom, colonnes = 2):
    plt.legend(loc = 'upper center', bbox_to_anchor = (0.5, -0.37 if nom == '01_profil' else -0.19), ncol = colonnes, fontsize = 15)
    plt.tight_layout()
    os.makedirs(DOSSIER_FIGURES, exist_ok=True)
    plt.savefig(os.path.join(DOSSIER_FIGURES, nom + '.png'), dpi = 300, bbox_inches = 'tight')
    plt.close()

def courbe(r):
    table = read_polar(r).set_index('Alpha')
    return table.reindex(grille()).reset_index()

def mesures(ax, table, x, y, couleur, marque, nom):
    ax.plot(table[x], table[y], marque, color = couleur, label = nom, ms = 7, zorder = 5)
    ecarts = barres(table, y)
    if np.isfinite(ecarts).any():
        ax.errorbar(table[x], table[y], yerr = ecarts, fmt = 'none', capsize = 3, color = couleur)


# 2. Comparaison commune des coefficients de force et de moment
@lru_cache(maxsize=1)
def polaire_panneaux():
    angles = np.arange(0, 20.01, 0.5)
    return angles, [solve_panel(panel_geometry(), angle) for angle in angles]

def charge(coeff, cle, titre, unite):
    angles, panneaux = polaire_panneaux()
    inv = courbe(0)
    ax = figure(titre, 'Incidence 2D ou effective (deg)', unite, (10, 8))
    if cle != 'Cdp':
        mince = portance(angles) if cle == 'Cl' else moment(angles)
        champ = 'cl_cp' if cle == 'Cl' else 'cm_c4'
        ax.plot(angles, mince, 'k:', label = 'Profil mince')
        ax.plot(angles, [p[champ] for p in panneaux], 'k--', label = 'Hess-Smith')
        ax.plot(inv.Alpha, inv[cle], '-.', color = '0.5', label = 'XFOIL non visqueux')
    else:
        ax.axhline(0, ls = ':', color = 'black', label = 'Limite non visqueuse')
    for r, couleur in zip(REGIMES, COULEURS):
        xf = courbe(r)
        ax.plot(xf.Alpha, xf[cle], color = couleur, marker = '.', ms = 3, label = f'XFOIL {r}')
        t = coeff[coeff.regime == r]
        mesures(ax, t[t.angle < 20], 'eff', cle, couleur, 'o', f'Essais {r}')
        mesures(ax, t[t.angle == 20], 'eff', cle, couleur, 'x', '20 deg, LLT extrapolée' if r == REGIMES[0] else None)
    ax.set_xlim(-0.5, 20)
    sauver('06_' + cle)


# 3. Affichage des PNG déjà enregistrés
def afficher(noms):
    # L'affichage relit les PNG en résolution écran; les originaux à 300 dpi
    # restent intacts. Les 29 fenêtres sont ouvertes sans recalcul des figures.
    with plt.rc_context({'figure.max_open_warning': 0}):
        for nom in noms:
            fig, ax = plt.subplots(figsize = (8, 6))
            with Image.open(os.path.join(DOSSIER_FIGURES, nom)) as image:
                image.thumbnail((1600, 1200))
                ax.imshow(np.asarray(image))
            ax.axis('off')
            fig.subplots_adjust(left = 0, right = 1, top = 1, bottom = 0)
            fig.canvas.manager.set_window_title(nom)
        plt.show()
