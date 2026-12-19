import pytest

from residences.erreurs import ErreurMetier  # A ADAPTER si le nom differe
from residences.services import paiement


class FauxPaiement:
    """Petit objet pour tester sans base de donnees."""

    def __init__(self, nb_mois):
        self.nb_mois = nb_mois


def test_premier_paiement_moins_de_3_mois_refuse():
    with pytest.raises(ErreurMetier):
        paiement.verifier_nb_mois(2, premier_paiement=True)


def test_premier_paiement_3_mois_accepte():
    paiement.verifier_nb_mois(3, premier_paiement=True)


def test_paiement_suivant_1_mois_accepte():
    paiement.verifier_nb_mois(1, premier_paiement=False)


def test_montant():
    assert paiement.calculer_montant(3, 50000) == 150000


def test_total_mois_sur_plusieurs_paiements():
    paiements = [FauxPaiement(3), FauxPaiement(1), FauxPaiement(2)]
    assert paiement.total_mois_payes(paiements) == 6


def test_impaye_et_a_jour():

    residents = [("Aminata", "2026-01-01", [FauxPaiement(3)])]
    assert paiement.lister_impayes(residents, "2026-02-01") == []
    resultat = paiement.lister_impayes(residents, "2026-04-10")
    assert resultat[0][0] == "Aminata"
    assert resultat[0][1] > 0
