# Les tests contrôlent les effectifs du laboratoire et des cas physiques simples.
# La référence du groupe 9 est vérifiée avec le blocage de la version de Romain.
import numpy as np
from parametres import CHORD, SPAN, K1, S_TS2, xc, epaisseur, integrer, REGIMES
from soufflerie import analyser, sillage
from statistiques import traiter, barres
from polaires import importer_v4, read_polar, manquants
from panneaux import panel_geometry, solve_panel
from ligne_portante import lift_slope, solve_llt
from lancer_xfoil import commandes


# 1. Échantillonnage et répétabilité
def verifier():
    importer_v4()
    donnees = analyser()
    coeff, cp, cobra, profil = traiter(donnees)
    assert coeff.n.tolist() == [11, 5, 11, 6, 1, 11, 11, 3, 11, 1, 1, 11]
    assert len(cp) == 12 * 39 and len(profil) == 21
    assert coeff.loc[coeff.n == 1, 'Cl_std'].isna().all()
    assert cobra.n.item() == 12 and np.isnan(barres(cobra, 'Cd')[0])
    np.testing.assert_allclose(cobra.Cd.item(), 0.0093260244, atol=1e-9)
    np.testing.assert_allclose(cobra.Cd_std.item(), 0.0000874153, atol=1e-9)
    assert sillage(np.linspace(-0.05, 0.05, 21), np.ones(21))[3] == 0

    # Restaurer uniquement le terme du PS5 qui diffère du volume historique.
    ancien = epaisseur(xc, CHORD) + 5 * 0.18 * CHORD * 0.0021 * xc**2
    blocage = K1 * 2 * SPAN * integrer(ancien, xc * CHORD) / S_TS2**1.5
    essais = analyser(blocage)[0]
    groupe = essais[essais.fichier.str.startswith('group_9_')].sort_values('fichier')
    np.testing.assert_allclose(groupe.Cl, [0.000573, 0.786812, 0.467252, 0.005311, 0.715943, 0.988580], atol=1e-6)
    np.testing.assert_allclose(groupe.Cdp, [0.016009, 0.003798, 0.200147, 0.012733, -0.006525, 0.009360], atol=1e-6)

    # Symétrie, convergence des modes et couverture des calculs archivés
    assert abs(epaisseur(1, CHORD)) < 1e-12
    assert abs(solve_panel(panel_geometry(), 0)['cl_cp']) < 1e-10
    for r, n in zip(REGIMES, [5, 4]):
        pente = lift_slope(r)
        assert abs(solve_llt(pente, 30)[2] - solve_llt(pente, 60)[2]) < 1e-6
        assert len(manquants(read_polar(r))) == n
    for re in (150000, 300000, 450000, 600000):
        assert not read_polar(re).empty
    sequence = commandes(216000, 160, 250).splitlines()
    assert sequence[sequence.index('VPAR') + 1] == 'N 9'
    assert 'ASEQ 0 25 0.5' in sequence
    assert 'VPAR' not in commandes(0, 160, 250)
    print('Contrôles réussis sur les mesures, les modèles et les entrées XFOIL.')


# 2. Exécution indépendante des figures
if __name__ == '__main__':
    verifier()
