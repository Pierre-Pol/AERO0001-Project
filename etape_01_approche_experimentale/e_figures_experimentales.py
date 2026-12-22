# Visualise le profil instrumenté puis la correction de l’incidence effective.
from outils_communs.parametres import REGIMES
from etape_02_approche_theorique_numerique.b_hess_smith import generate_naca0018
from outils_communs.style_graphiques import figure, sauver, COULEURS


# 1. Dispositif expérimental et incidence effective
def dispositif(coeff, cp):
    ax = figure('Pressure taps at z = 0.545 m', 'x/c', 'y/c', (10, 5))
    x, y = generate_naca0018()
    ax.plot(x, y, color = '#006ea6', label = 'NACA0018')
    prises = cp.drop_duplicates('prise')
    haut = prises[prises.y >= 0]
    bas = prises[prises.y < 0]
    ax.scatter(haut.x, haut.y, color = '#a42e38', marker = 'o', label = 'Upper taps', zorder = 3)
    ax.scatter(bas.x, bas.y, color = '#d08000', marker = 's', label = 'Lower taps', zorder = 3)
    ax.axvline(0.25, color = 'green', ls = ':', label = 'Quarter chord')
    ax.set_aspect('equal')
    sauver('01_profil', 2)

    ax = figure('Correction locale de la ligne portante', 'Incidence géométrique (deg)', 'Incidence effective (deg)')
    ax.plot([0, 20], [0, 20], 'k:', label = 'Sans correction')
    for r, couleur in zip(REGIMES, COULEURS):
        t = coeff[coeff.regime == r]
        ax.plot(t.angle, t.eff, 'o-', color = couleur, label = f'Re = {r}')
    sauver('02_incidence')
