# Les figures suivent les questions de la présentation. Les courbes numériques
# sont interrompues aux angles absents et les points expérimentaux restent distincts.
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from parametres import REGIMES, CHORD, DATA, ANGLES, PANNEAUX
from polaires import read_polar, read_cp
from panneaux import panel_geometry, solve_panel, generate_naca0018
from couche_limite import thwaites, negative_regions
from statistiques import barres


# 1. Présentation commune et sauvegarde près de ce script
COULEURS = ['#006ea6', '#c24a16']
plt.rcParams.update({'font.size': 15, 'axes.titlesize': 15, 'legend.fontsize': 15, 'axes.labelsize': 15})

def figure(titre, x, y, taille=(8, 6)):
    fig, ax = plt.subplots(figsize=taille)
    ax.set(title=titre, xlabel=x, ylabel=y)
    ax.grid(True, alpha=0.25)
    ax.tick_params(labelsize=15)
    # Pour imposer les graduations, utiliser ax.set_xticks([...]) et ax.set_yticks([...]).
    return ax

def sauver(nom, colonnes=2):
    plt.legend(loc='upper center', bbox_to_anchor=(0.5, -0.37 if nom == '01_profil' else -0.19), ncol=colonnes, fontsize=15)
    plt.tight_layout()
    dossier = os.path.dirname(os.path.abspath(__file__))
    plt.savefig(os.path.join(dossier, nom + '.png'), dpi = 300, bbox_inches = 'tight')
    if not nom.startswith(('03_', '05_cp_2.16e5_20', '06_Cl', '06_Cdp', '07_frottement', '08_sillage', '09_finesse')):
        plt.close()

def courbe(r, nc=9):
    pas = 0.5 if r in REGIMES else 0.25
    table = read_polar(r, nc).set_index('Alpha')
    return table.reindex(np.arange(0, 25.001, pas)).reset_index()

def mesures(ax, table, x, y, couleur, marque, nom):
    ax.plot(table[x], table[y], marque, color=couleur, label=nom, ms=7, zorder=5)
    ecarts = barres(table, y)
    if np.isfinite(ecarts).any():
        ax.errorbar(table[x], table[y], yerr=ecarts, fmt='none', capsize=3, color=couleur)


# 2. Dispositif et vérification de la méthode des panneaux
def dispositif(coeff, cp, controle):
    ax = figure('Section instrumentée du NACA 0018', 'x/c', 'y/c', (10, 5))
    x, y = generate_naca0018()
    ax.plot(x, y, color='black', label='Profil PS5')
    prises = cp.drop_duplicates('prise')
    ax.scatter(prises.x, prises.y, label='39 prises')
    ax.scatter(0.25, 0, marker='+', s=130, label='Moment à c/4')
    ax.set_aspect('equal')
    sauver('01_profil', 3)

    ax = figure('Correction locale de la ligne portante', 'Incidence géométrique (deg)', 'Incidence effective (deg)')
    ax.plot([0, 20], [0, 20], 'k:', label='Sans correction')
    for r, couleur in zip(REGIMES, COULEURS):
        t = coeff[coeff.regime == r]
        ax.plot(t.angle, t.eff, 'o-', color=couleur, label=f'Re = {r}')
    sauver('02_incidence')

    ax = figure('Hess-Smith à 5 deg', 'Nombre de panneaux', 'Cl')
    n, cp_portance, kj = controle
    ax.plot(n, cp_portance, 'o-', label='Pressions')
    ax.plot(n, kj, 's--', label='Kutta-Joukowski')
    ax.axvline(PANNEAUX, color='grey', ls=':', label='Choix retenu')
    sauver('03_convergence')

    ax = figure('Comparaison non visqueuse à 7,42 deg', 'x/c', 'Cp')
    p = solve_panel(panel_geometry(), 7.42)
    xf = pd.read_csv(os.path.join(DATA, 'xfoil_cp_inviscid_alfa_7.42.csv'))
    ax.plot(p['x_c'], p['cp'], '--', label='Hess-Smith')
    ax.plot(xf.x, xf.Cp, label='XFOIL')
    ax.invert_yaxis()
    sauver('04_validation_cp')


# 3. Pressions locales et transitions estimées sur chaque face
def pressions(coeff, cp):
    for r in REGIMES:
        polaire = read_polar(r)
        for angle in ANGLES:
            t = cp[(cp.regime == r) & (cp.angle == angle)]
            eff = coeff.loc[(coeff.regime == r) & (coeff.angle == angle), 'eff'].item()
            titre = f'Re = {r} | {angle} deg géom. | {eff:.2f} deg eff.'
            if angle == 20:
                titre += ' (LLT extrapolée)'
            ax = figure(titre, 'x/c', 'Cp', (10, 7))
            # Les six comparaisons de Romain utilisent les fichiers Cp validés.
            # Aux autres angles, Hess-Smith se calcule directement à l'angle effectif.
            calcul = eff
            if angle in (0, 10, 20):
                calcul, xf = read_cp(r, eff)
                ax.plot(xf.x, xf.Cp, label=f'XFOIL visqueux {calcul:g} deg')
                bord = int(xf.x.argmin())
                for face, cle in [(xf.iloc[:bord + 1], 'Top_Xtr'), (xf.iloc[bord:], 'Bot_Xtr')]:
                    xtr = np.interp(calcul, polaire.Alpha, polaire[cle])
                    face = face.sort_values('x')
                    if face.x.min() <= xtr < 1 and xtr <= face.x.max():
                        label = 'Transition' if calcul in polaire.Alpha.values else 'Transition interpolée'
                        if label in ax.get_legend_handles_labels()[1]:
                            label = None
                        ax.plot(xtr, np.interp(xtr, face.x, face.Cp), 'kD', mfc='white', label=label)
            p = solve_panel(panel_geometry(), calcul)
            ax.plot(p['x_c'], p['cp'], '--', color='0.3', label=f'Hess-Smith {calcul:.2f} deg')
            mesures(ax, t[t.y >= 0], 'x', 'Cp', '#a42e38', 'o', 'Extrados mesuré')
            mesures(ax, t[t.y < 0], 'x', 'Cp', '#d08000', 's', 'Intrados mesuré')
            ax.invert_yaxis()
            sauver(f'05_cp_{r}_{angle:02d}')


# 4. Forces et moment au quart de corde
def charges(coeff):
    angles = np.arange(0, 20.01, 0.5)
    panneaux = [solve_panel(panel_geometry(), angle) for angle in angles]
    inv = courbe(0)
    for cle, titre in [('Cl', 'Portance'), ('Cm', 'Moment à c/4'), ('Cdp', 'Traînée de pression')]:
        ax = figure(titre, 'Incidence 2D ou effective (deg)', cle, (10, 8))
        if cle != 'Cdp':
            mince = 2 * np.pi * np.deg2rad(angles) if cle == 'Cl' else np.zeros_like(angles)
            champ = 'cl_cp' if cle == 'Cl' else 'cm_c4'
            ax.plot(angles, mince, 'k:', label='Profil mince')
            ax.plot(angles, [p[champ] for p in panneaux], 'k--', label='Hess-Smith')
            ax.plot(inv.Alpha, inv[cle], '-.', color='0.5', label='XFOIL non visqueux')
        else:
            ax.axhline(0, ls=':', color='black', label='Limite non visqueuse')
        for r, couleur in zip(REGIMES, COULEURS):
            xf = courbe(r)
            ax.plot(xf.Alpha, xf[cle], color=couleur, marker='.', ms=3, label=f'XFOIL {r}')
            t = coeff[coeff.regime == r]
            mesures(ax, t[t.angle < 20], 'eff', cle, couleur, 'o', f'Essais {r}')
            mesures(ax, t[t.angle == 20], 'eff', cle, couleur, 'x', '20 deg, LLT extrapolée' if r == REGIMES[0] else None)
        ax.set_xlim(-0.5, 20)
        sauver('06_' + cle)


# 5. Séparation, transition et retour à un frottement positif
def couche():
    angles = np.arange(0, 20.01, 0.5)
    for face, nom, colonne in [('upper', 'Extrados', 'Top_Xtr'), ('lower', 'Intrados', 'Bot_Xtr')]:
        ax = figure(nom + ' | Couche limite', 'Incidence 2D (deg)', 'Position x/c', (10, 7))
        for r, couleur in zip(REGIMES, COULEURS):
            valeurs = [(sep, tr) for a in angles for cote, sep, tr in thwaites(a, float(r)) if cote == face]
            sep, tr = np.array(valeurs).T
            if r == REGIMES[0]:
                ax.plot(angles, sep, 'k--', label='Séparation de Thwaites')
            if np.isfinite(tr).any():
                ax.plot(angles, tr, '^', color=couleur, label=f'Michel {r}')
            print(f'{nom}, Re = {r}, transitions attachées selon Michel = {np.isfinite(tr).sum()}/{len(angles)}')
            xf = courbe(r)
            ax.plot(xf.Alpha, xf[colonne], color=couleur, label=f'Transition XFOIL {r}')
        ax.set_xlim(0, 20)
        sauver('07_' + face)

    ax = figure("Frottement à 0 deg sur l'extrados", 'x/c', 'Cf', (10, 7))
    ax.axhline(0, ls=':', color='0.3')
    for r, couleur in zip(REGIMES, COULEURS):
        table = pd.read_csv(os.path.join(DATA, f'xfoil_bl_re_{r}_ncrit_9_alfa_0.csv'))
        haut = table[table.side == 'upper'].sort_values('x')
        x, cf = haut.x.to_numpy(), haut.Cf.to_numpy()
        if len(x) < 30 or not np.isfinite(cf).all() or not np.allclose(haut.Re, float(r)) or not np.allclose(haut.Alpha, 0):
            raise ValueError(f'Profil de frottement incohérent pour Re = {r}')
        tr = haut.Xtr.iloc[0]
        ax.plot(x[x >= 0.30], cf[x >= 0.30], color=couleur, label=f'Re = {r}')
        ax.plot(tr, np.interp(tr, x, cf), 'D', color=couleur, mfc='white', label='Transition' if r == REGIMES[0] else None)
        for debut, fin in negative_regions(x, cf):
            print(f'Re = {r}, séparation à {debut:.4f}, transition à {tr:.4f}, recollement à {fin:.4f}')
            if np.isfinite([debut, fin]).all():
                ax.axvspan(debut, fin, color=couleur, alpha=0.12, label='Écoulement inversé')
    sauver('07_frottement')


# 6. Déficit de vitesse et décomposition numérique de la traînée
def trainee(cobra, profil):
    ax = figure('Sillage moyen à 0 deg', 'u/Uinf', 'y/c')
    ax.errorbar(profil.rapport, profil.y / CHORD, xerr=np.nan_to_num(barres(profil, 'rapport')), fmt='o-', label='12 traversées')
    ax.axvline(1, ls='--', color='0.4', label='Vent extérieur')
    sauver('08_sillage')
    xf = courbe(REGIMES[1])
    ax = figure('Traînée de section à haut Reynolds', 'Incidence 2D (deg)', 'Cd', (10, 7))
    ax.plot(xf.Alpha, xf.Cd, label='Totale XFOIL')
    ax.plot(xf.Alpha, xf.Cdp, '--', label='Pression XFOIL')
    ax.plot(xf.Alpha, xf.Cd - xf.Cdp, ':', label='Frottement XFOIL')
    mesures(ax, cobra, 'angle', 'Cd', 'green', '*', f'Cobra, Re = {cobra.Re.item():.0f}')
    sauver('08_trainee')


# 7. Performances et sensibilité à la transition
def performances():
    for nom in ['Finesse', 'Polaire']:
        finesse = nom == 'Finesse'
        ax = figure(nom + ' | XFOIL visqueux', 'Incidence 2D (deg)' if finesse else 'Cd', 'Cl/Cd' if finesse else 'Cl')
        for r, couleur in zip(REGIMES, COULEURS):
            xf = courbe(r)
            if finesse:
                rapport = xf.Cl / xf.Cd.where(xf.Cd > 0)
                ax.plot(xf.Alpha, rapport, marker='.', ms=3, color=couleur, label=f'Re = {r}')
                i = rapport.idxmax()
                ax.plot(xf.Alpha[i], rapport[i], '*', ms=12, color=couleur)
                print(f'Re = {r}, finesse maximale calculée = {rapport[i]:.2f} à {xf.Alpha[i]:g} deg')
            else:
                ax.plot(xf.Cd, xf.Cl, color=couleur, label=f'Re = {r}')
        sauver('09_' + nom.lower())
    for r in (150000, 300000, 450000, 600000, *REGIMES):
        ax = figure(f'Sensibilité à Ncrit | Re = {r}', 'Incidence 2D (deg)', 'Cd', (9, 7))
        for nc in (5, 7, 9, 11, 13):
            if r in REGIMES and nc > 9 and not os.path.isfile(os.path.join(DATA, f'xfoil_polar_re_{r}_ncrit_{nc}.csv')):
                continue
            xf = courbe(r, nc)
            ax.plot(xf.Alpha, xf.Cd, label=f'Ncrit = {nc}')
        sauver(f'10_ncrit_{r}', 3)
    ax = figure('Influence du Reynolds | Ncrit = 9', 'Incidence 2D (deg)', 'Cl', (9, 7))
    for r in (150000, REGIMES[0], 300000, 450000, 600000, REGIMES[1]):
        xf = courbe(r)
        ax.plot(xf.Alpha, xf.Cl, label=f'Re = {r}')
    sauver('10_reynolds', 3)
