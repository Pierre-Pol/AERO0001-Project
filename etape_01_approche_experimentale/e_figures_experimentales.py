# Visualise le profil instrumenté puis la correction de l’incidence effective.
from outils_communs.parametres import REGIMES
from etape_02_approche_theorique_numerique.b_hess_smith import generate_naca0018
from outils_communs.style_graphiques import figure, sauver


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

    ax = figure('Linear LLT correction (AR = 4.8)', 'Geometric angle [deg]', 'Induced angle [deg]')
    for r, couleur in zip(REGIMES, ['#d08000', '#006ea6']):
        t = coeff[coeff.regime == r].sort_values('angle')
        induit = t.angle - t.eff
        non_nul = t.angle != 0
        rapport = (induit[non_nul] / t.angle[non_nul]).mean()
        ax.plot(t.angle, induit, color = couleur, label = f'Re = {r}: αi/α = {rapport:.3f}')
    ax.axvspan(10, 20, color = '0.5', alpha = 0.12, label = 'High-angle caution')
    sauver('02_incidence')
