# Ce lanceur facultatif prépare des calculs indépendants des références de Romain.
# Il conserve les commandes, les journaux et les angles réellement obtenus.
import argparse
import os
import shutil
import subprocess
import tempfile
import numpy as np
from parametres import DOSSIER
from polaires import lire_brut, manquants


# 1. Commandes du solveur pour une polaire ou une incidence isolée
def commandes(reynolds, nc, points, iterations, angle=None):
    lignes = ['PLOP', 'G', '', 'NACA 0018', 'PPAR', f'N {points}', '', '', 'PANE', 'OPER']
    if reynolds:
        lignes.extend([f'VISC {reynolds}', 'VPAR', f'N {nc}', ''])
    lignes.extend([f'ITER {iterations}', 'PACC', 'calcul.polar', ''])
    if angle is None:
        lignes.append('ASEQ 0 25 0.5')
    else:
        lignes.extend([f'ALFA {angle}', 'CPWR pression.dat'])
        if reynolds:
            lignes.append('DUMP couche.dat')
    lignes.extend(['PACC', '', 'QUIT', ''])
    return '\n'.join(lignes)


# 2. Un dossier par tentative pour ne jamais écraser les résultats d'origine
def calcul(exe, re, nc, points, iterations, angle=None):
    racine = os.path.join(DOSSIER, 'calculs_xfoil')
    os.makedirs(racine, exist_ok=True)
    dossier = tempfile.mkdtemp(prefix=f'Re{re}_N{nc}_{points}pts_{iterations}it_', dir=racine)
    texte = commandes(re, nc, points, iterations, angle)
    with open(os.path.join(dossier, 'commandes.txt'), 'w', encoding='ascii') as fichier:
        fichier.write(texte)
    print(dossier)
    with open(os.path.join(dossier, 'journal.txt'), 'w') as journal:
        try:
            execution = subprocess.run([exe], cwd=dossier, input=texte, text=True, stdout=journal, stderr=subprocess.STDOUT, timeout=180)
        except subprocess.TimeoutExpired:
            print('Délai dépassé. Consulter le journal.')
            return None
    if execution.returncode:
        print(f'Code de sortie {execution.returncode}. Consulter le journal.')
    try:
        table = lire_brut(os.path.join(dossier, 'calcul.polar'))
    except (OSError, ValueError) as erreur:
        print(erreur)
        return None
    table.to_csv(os.path.join(dossier, 'polaire.csv'), index=False)
    if angle is None:
        print('Angles absents (deg)', manquants(table))
    elif not np.isclose(table.Alpha, angle, atol=0.00051).any():
        print('Incidence demandée absente. Écarter les sorties Cp et couche limite.')
        return None
    return table


# 3. Études séparées, à lancer explicitement
def main():
    parser = argparse.ArgumentParser(description='Calculs XFOIL facultatifs pour le NACA 0018')
    parser.add_argument('mode', choices=['polaire', 'maillage', 'sensibilite', 'grille'])
    parser.add_argument('--exe', default=os.path.join(DOSSIER, 'XFOIL', 'xfoil.exe'))
    parser.add_argument('--re', type=int, default=216000)
    parser.add_argument('--ncrit', type=float, default=9)
    parser.add_argument('--points', type=int, nargs='+', default=[160])
    parser.add_argument('--iterations', type=int, default=250)
    parser.add_argument('--angle', type=float)
    args = parser.parse_args()
    exe = shutil.which(args.exe)
    if not exe:
        parser.error('Indiquer le chemin du solveur avec --exe.')
    exe = os.path.abspath(exe)
    if args.mode == 'maillage' and (args.angle is None or len(args.points) < 2):
        parser.error('Choisir une incidence et au moins deux nombres de points.')
    if args.mode in ('grille', 'sensibilite'):
        regimes = (150000, 216000, 300000, 450000, 600000, 677000) if args.mode == 'grille' else (216000, 677000)
        niveaux = (5, 7, 9, 11, 13) if args.mode == 'grille' else (11, 13)
        for re in regimes:
            for nc in niveaux:
                calcul(exe, re, nc, args.points[0], args.iterations)
        return
    for points in args.points:
        table = calcul(exe, args.re, args.ncrit, points, args.iterations, args.angle)
        if table is not None and args.angle is not None:
            print(f'{points} points demandés')
            print(table.to_string(index=False))

if __name__ == '__main__':
    main()
