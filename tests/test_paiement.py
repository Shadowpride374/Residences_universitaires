import pytest

from residences.dates import en_date, fin_de_couverture
from residences.erreurs import PaiementInsuffisantError
from residences.repositories.logement_repo import lister_paiements
from residences.services.paiement import (
    calculer_montant,
    date_paye_jusqu_au,
    enregistrer_paiement,
    est_a_jour,
    lister_impayes,
    verifier_nb_mois,
)
from tests.outils import creer_cadre_minimal, inscrire


def test_montants():
    assert calculer_montant(3) == 30000
    assert calculer_montant(9) == 90000


def test_premier_paiement_de_2_mois_refuse():
    with pytest.raises(PaiementInsuffisantError):
        verifier_nb_mois(2, True)


def test_paiement_suivant_de_1_mois_accepte():
    verifier_nb_mois(1, False)  # ne doit pas lever d'erreur


def test_fin_de_couverture():
    assert fin_de_couverture(en_date("2026-10-01"), 3) == en_date("2026-12-31")
    assert fin_de_couverture(en_date("2026-10-15"), 3) == en_date("2027-01-14")


def test_date_paye_jusqu_au(conn):
    cadre = creer_cadre_minimal(conn)
    _resident_id, aff_id = inscrire(conn, cadre["chambre_g4"], "M", "2026-10-01", 3)
    assert date_paye_jusqu_au(conn, aff_id) == "2026-12-31"
    # un deuxième paiement de 1 mois allonge la couverture
    enregistrer_paiement(conn, aff_id, 1, "2026-12-20")
    assert date_paye_jusqu_au(conn, aff_id) == "2027-01-31"
    assert len(lister_paiements(conn, aff_id)) == 2


def test_a_jour_puis_en_retard(conn):
    cadre = creer_cadre_minimal(conn)
    _resident_id, aff_id = inscrire(conn, cadre["chambre_g4"], "M", "2026-10-01", 3)
    assert est_a_jour(conn, aff_id, "2026-12-31") is True
    assert est_a_jour(conn, aff_id, "2027-01-05") is False
    impayes = lister_impayes(conn, "2027-01-05")
    assert len(impayes) == 1
    assert impayes[0][1] == 5  # 5 jours de retard
