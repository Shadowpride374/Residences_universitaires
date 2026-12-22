
import pytest

from residences.erreurs import ErreurMetier
from residences.services.affectation import (
    inscrire_et_affecter, terminer_sejour)
from tests.outils import creer_cadre_minimal, inscrire

DONNEES = {"matricule": "X1", "nom": "Test", "prenom": "Jean", "sexe": "M",
           "filiere": "Info", "niveau": "L1", "telephone": "90000000"}


@pytest.mark.parametrize("chambre, mois", [
    ("chambre_f3", 3),   # mauvais genre
    ("chambre_g3", 2),   # moins de 3 mois
])
def test_inscription_refusee(conn, chambre, mois):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(ErreurMetier):
        inscrire_et_affecter(conn, DONNEES, cadre[chambre], "2026-10-01", mois)


def test_chambre_pleine_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    for _ in range(3):
        inscrire(conn, cadre["chambre_g3"])
    with pytest.raises(ErreurMetier):
        inscrire(conn, cadre["chambre_g3"])


def test_fin_de_sejour(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, _ = inscrire(conn, cadre["chambre_g3"])
    terminer_sejour(conn, resident_id, "2026-12-31")
    with pytest.raises(ErreurMetier):   # déjà parti
        terminer_sejour(conn, resident_id, "2026-12-31")