# Compare la traînée de pression, le sillage Cobra et la décomposition XFOIL.
import numpy as np
from outils_communs.parametres import CHORD, REGIMES
from etape_01_approche_experimentale.d_statistiques import barres
from outils_communs.style_graphiques import figure, sauver, courbe, mesures, charge


# 1. Traînée de pression
def pression(coeff):
    charge(coeff, 'Cdp', 'Traînée de pression', r'$C_{d,p}$ [-]')


# 2. Sillage et décomposition numérique de la traînée
def trainee(cobra, profil):
    ax = figure('Sillage moyen à 0 deg', r'$u/U_\infty$ [-]', 'y/c [-]')
    ax.errorbar(profil.rapport, profil.y / CHORD, xerr = np.nan_to_num(barres(profil, 'rapport')), fmt = 'o-', label = '12 traversées')
    ax.axvline(1, ls = '--', color = '0.4', label = 'Vent extérieur')
    sauver('08_sillage')
    xf = courbe(REGIMES[1])
    ax = figure('Traînée de section à haut Reynolds', 'Incidence 2D (deg)', r'$C_d$ [-]', (10, 7))
    ax.plot(xf.Alpha, xf.Cd, label = 'Totale XFOIL')
    ax.plot(xf.Alpha, xf.Cdp, '--', label = 'Pression XFOIL')
    frottement = (xf.Cd - xf.Cdp).where(xf.Cd >= xf.Cdp)
    ax.plot(xf.Alpha, frottement, ':', label = 'Frottement estimé (Cd-Cdp)')
    incoherents = xf.Cdp > xf.Cd
    if incoherents.any():
        ax.plot(xf.Alpha[incoherents], xf.Cdp[incoherents], 'rx', label = 'Décomposition incohérente')
    mesures(ax, cobra, 'angle', 'Cd', 'green', '*', f'Cobra, Re = {cobra.Re.item():.0f}')
    sauver('08_trainee')
