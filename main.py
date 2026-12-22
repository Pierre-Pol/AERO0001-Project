# Point d'entrée autonome : produit les simulations XFOIL, traite les mesures,
# valide les modèles et construit les figures. Les calculs et figures déjà
# disponibles sont relus si leurs entrées et leurs fichiers n'ont pas changé.
import argparse
import os
import cache
from parametres import DOSSIER, DATA, BLOCAGE, VOLUME
from lancer_xfoil import executable, preparer
from soufflerie import analyser
from statistiques import traiter, enregistrer, lire_resultats
from validation import verifier, convergence
from graphiques import figures
from xfoil_convergence_viscous import etudier, NOMS
from llt_convergence import etudier as etudier_llt, NOM_FIGURE as FIGURE_LLT


# 1. Calcul des corrections et des statistiques expérimentales
def experimentales(actifs, force=False):
    dossier = os.path.join(DOSSIER, 'resultats')
    zip_mesures = os.path.join(DATA, 'students_data.zip')
    if not os.path.isfile(zip_mesures):
        raise FileNotFoundError('Placer les données originales students_data.zip dans donnees/.')
    signature = cache.cle({'mesures': cache.empreinte(zip_mesures),
                           'polaires': {re: cache.empreinte(os.path.join(actifs[re], 'polaire.csv')) for re in (216000, 677000)},
                           'sources': cache.sources(DOSSIER, ['parametres.py', 'soufflerie.py', 'ligne_portante.py', 'statistiques.py', 'polaires.py'])})
    noms = [nom + '.csv' for nom in ('coefficients', 'pressions', 'cobra', 'profil_cobra', 'essais', 'traversees')]
    if not force and cache.lire(dossier, 'cache_experimental.json', signature):
        print('Mesures corrigées et statistiques en cache.')
        return lire_resultats()
    individuels = analyser()
    resultats = traiter(individuels)
    enregistrer(resultats, individuels)
    cache.enregistrer(dossier, 'cache_experimental.json', signature, noms)
    return lire_resultats()


# 2. Comparaisons et figures : recalcul uniquement si une entrée a changé
def comparaisons(actifs, resultats, force=False):
    dossier = os.path.join(DOSSIER, 'graphiques')
    resultats_dossier = os.path.join(DOSSIER, 'resultats')
    # Retirer seulement l'ancien PNG redondant avec 06_Cl.
    ancien = os.path.join(dossier, '10_reynolds.png')
    if os.path.isfile(ancien):
        os.remove(ancien)
    signature = cache.cle({'experiences': cache.empreinte(os.path.join(resultats_dossier, 'cache_experimental.json')),
                           'simulations': {re: cache.empreinte(os.path.join(chemin, 'cache.json')) for re, chemin in actifs.items()},
                           'sources': cache.sources(DOSSIER, ['graphiques/figures.py', 'panneaux.py', 'couche_limite.py', 'validation.py', 'parametres.py'])})
    if not force and cache.lire(dossier, 'cache_figures.json', signature):
        print('Figures de comparaison en cache.')
        return
    coefficients, cp, cobra, profil = resultats
    verifier(coefficients)
    controle = convergence()
    figures.dispositif(coefficients, cp, controle)
    figures.pressions(coefficients, cp)
    figures.charges(coefficients)
    figures.couche()
    figures.trainee(cobra, profil)
    figures.performances()
    cache.enregistrer(dossier, 'cache_figures.json', signature, figures.noms_figures())


# 3. Lancement global
def main():
    parser = argparse.ArgumentParser(description='Projet NACA 0018 autonome')
    parser.add_argument('--exe', help='Chemin vers XFOIL (facultatif sous Windows)')
    parser.add_argument('--force', action='store_true', help='Recalculer tous les résultats')
    parser.add_argument('--no-show', action='store_true', help='Enregistrer les graphes sans fenêtres')
    args = parser.parse_args()
    if not os.path.isfile(os.path.join(DATA, 'students_data.zip')):
        parser.error('Placer students_data.zip dans donnees/ (données brutes du laboratoire).')
    exe = executable(args.exe)
    actifs = preparer(exe, args.force)
    resultats = experimentales(actifs, args.force)
    coefficients, _, cobra, _ = resultats
    print(f'Volume = {VOLUME:.6f} m3, blocage = {100 * BLOCAGE:.4f} %')
    print(coefficients[['regime', 'angle', 'eff', 'n', 'Cl', 'Cl_std', 'Cdp', 'Cm']].round(5).to_string(index=False))
    print(f'Cobra, Cd moyen = {cobra.Cd.item():.6f}, écart-type = {cobra.Cd_std.item():.7f}')
    comparaisons(actifs, resultats, args.force)
    etudier(exe, args.force, actifs)
    etudier_llt(args.force)
    print('Résultats : resultats/ ; graphiques : graphiques/.')
    if not args.no_show:
        figures.afficher(figures.noms_figures() + NOMS + [FIGURE_LLT])

if __name__ == '__main__':
    main()
