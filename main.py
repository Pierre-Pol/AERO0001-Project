# Ce programme traite les données du laboratoire et compare les coefficients
# de section aux modèles 2D. Il utilise les résultats XFOIL déjà disponibles.
import matplotlib.pyplot as plt
from parametres import BLOCAGE, VOLUME
from polaires import importer_v4
from soufflerie import analyser
from statistiques import traiter, enregistrer
from validation import verifier, convergence
from graphiques import figures


# 1. Corrections et statistiques
def main():
    importer_v4()
    individuels = analyser()
    resultats = traiter(individuels)
    coefficients, cp, cobra, profil = resultats
    enregistrer(resultats, individuels)
    print(f'Volume = {VOLUME:.6f} m3, blocage = {100 * BLOCAGE:.4f} %')
    print(coefficients[['regime', 'angle', 'eff', 'n', 'Cl', 'Cl_std', 'Cdp', 'Cm']].round(5).to_string(index=False))
    print(f'Cobra, Cd moyen = {cobra.Cd.item():.6f}, écart-type = {cobra.Cd_std.item():.7f}')

    # Vérifications indépendantes et figures de comparaison
    verifier(coefficients)
    controle = convergence()
    figures.dispositif(coefficients, cp, controle)
    figures.pressions(coefficients, cp)
    figures.charges(coefficients)
    figures.couche()
    figures.trainee(cobra, profil)
    figures.performances()
    plt.show()


# 2. Lancement depuis le terminal
if __name__ == '__main__':
    main()
