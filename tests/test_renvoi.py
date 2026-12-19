import pytest

from residences.enums import CauseRenvoi
from residences.erreurs import DonneeInvalideError
from residences.repositories.entretien_repo import lister_renvois_resident
from residences.repositories.logement_repo import lire_affectation, lire_resident
from residences.services.renvoi import renvoyer_resident
from tests.outils import creer_cadre_minimal, inscrire


def test_cause_autre_sans_description_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"])
    with pytest.raises(DonneeInvalideError):
        renvoyer_resident(conn, resident_id, CauseRenvoi.AUTRE, "",
                          "2026-11-01", "Directeur")


def test_renvoi_hors_inspection(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"])
    renvoi_id = renvoyer_resident(conn, resident_id, CauseRenvoi.COMPORTEMENT,
                                  "Bagarre", "2026-11-01", "Directeur")
    assert lire_affectation(conn, aff_id).motif_fin == "RENVOI"
    assert lire_affectation(conn, aff_id).date_sortie == "2026-11-01"
    assert lire_resident(conn, resident_id).statut == "RENVOYE"
    renvois = lister_renvois_resident(conn, resident_id)
    assert len(renvois) == 1
    assert renvois[0].origine == "HORS_INSPECTION"
    assert renvois[0].inspection_id is None


def test_renvoi_sans_remboursement(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], nb_mois=9)
    renvoyer_resident(conn, resident_id, CauseRenvoi.IMPAYE, "x",
                      "2026-11-01", "Directeur")
    ligne = conn.execute("SELECT COUNT(*) FROM Remboursement").fetchone()
    assert ligne[0] == 0


def test_renvoi_sans_affectation_active_refuse(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"])
    renvoyer_resident(conn, resident_id, CauseRenvoi.COMPORTEMENT, "x",
                      "2026-11-01", "Recteur")
    with pytest.raises(DonneeInvalideError):
        renvoyer_resident(conn, resident_id, CauseRenvoi.COMPORTEMENT, "x",
                          "2026-11-02", "Recteur")


def test_date_de_renvoi_avant_l_entree_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 3)
    with pytest.raises(DonneeInvalideError):
        renvoyer_resident(conn, resident_id, CauseRenvoi.COMPORTEMENT, "x",
                          "2026-09-01", "Recteur")
