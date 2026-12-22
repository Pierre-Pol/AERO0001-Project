# Ces contrôles séparent les erreurs de discrétisation des limites physiques.
# Ils recensent aussi les points absents sans présumer de la cause.
import numpy as np
from panneaux import build_panel_geometry, solve_panel, panel_geometry
from polaires import read_polar, manquants
from ligne_portante import lift_slope, solve_llt
from parametres import REGIMES, PANNEAUX
from soufflerie import projection


# 1. Deux calculs indépendants de portance à 5 deg
def convergence():
    nombres = [40, 80, 160, 320, 640]
    cp, kj = [], []
    for n in nombres:
        geometrie = panel_geometry() if n == PANNEAUX else build_panel_geometry(n)
        resultat = solve_panel(geometrie, 5)
        cp.append(resultat['cl_cp'])
        kj.append(resultat['cl_kj'])
        print(f"{n} panneaux, Cl pression = {cp[-1]:.6f}, Cl circulation = {kj[-1]:.6f}, Cd résiduel = {resultat['cd_cp']:.6g}")
    return nombres, cp, kj


# 2. Modes impairs et points XFOIL absents
def verifier(coefficients):
    for r in REGIMES:
        pente = lift_slope(r)
        print(f'Re = {r}, pente = {pente:.4f} rad^-1')
        for n in (5, 10, 20, 30, 40, 60, 100):
            angle = 10 * solve_llt(pente, n)[2]
            print(f'  {n} modes, angle induit à 10 deg = {angle:.6f} deg')
        print('  Angles absents à Ncrit = 9 (deg)', manquants(read_polar(r)))
    for ligne in coefficients[coefficients.Cdp < 0].itertuples():
        angles = ligne.eff + np.array([-1, -0.5, 0, 0.5, 1])
        valeurs = projection(ligne.Cn, ligne.Ca, angles)[1]
        print(f'Cdp à Re = {ligne.regime}, {ligne.angle:g} deg pour un décalage de -1 à +1 deg par 0.5 deg', valeurs.round(5))
