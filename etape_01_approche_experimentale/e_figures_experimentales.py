# Visualise le profil instrumenté puis la correction de l’incidence effective.
from outils_communs.parametres import REGIMES
from etape_02_approche_theorique_numerique.b_hess_smith import generate_naca0018
from outils_communs.style_graphiques import figure, sauver, COULEURS


# 1. Dispositif expérimental et incidence effective
def dispositif(coeff, cp):
    ax = figure('Section instrumentée du NACA 0018', 'x/c [-]', 'y/c [-]', (10, 5))
    x, y = generate_naca0018()
    ax.plot(x, y, color = 'black', label = 'Profil PS5')
    prises = cp.drop_duplicates('prise')
    ax.scatter(prises.x, prises.y, label = '39 prises')
    ax.scatter(0.25, 0, marker = '+', s = 130, label = 'Moment à c/4')
    ax.set_aspect('equal')
    sauver('01_profil', 3)

    ax = figure('Correction locale de la ligne portante', 'Incidence géométrique (deg)', 'Incidence effective (deg)')
    ax.plot([0, 20], [0, 20], 'k:', label = 'Sans correction')
    for r, couleur in zip(REGIMES, COULEURS):
        t = coeff[coeff.regime == r]
        ax.plot(t.angle, t.eff, 'o-', color = couleur, label = f'Re = {r}')
    sauver('02_incidence')
