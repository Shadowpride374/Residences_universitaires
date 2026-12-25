from residences.enums import Etat, TypeCible
from residences.services.entretien import (
    cloturer_intervention,
    interventions_en_retard,
    ouvrir_intervention,
)
from residences.services.etat import etat_propre
from tests.outils import creer_cadre_minimal


def test_ouvrir_met_en_maintenance(conn):
    cadre = creer_cadre_minimal(conn)
    ouvrir_intervention(
        conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "PLOMBERIE", "Fuite", "2026-12-01"
    )
    assert (
        etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.EN_MAINTENANCE
    )


def test_cloturer_remet_en_bon_etat(conn):
    cadre = creer_cadre_minimal(conn)
    interv = ouvrir_intervention(
        conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "PLOMBERIE", "Fuite", "2026-12-01"
    )
    cloturer_intervention(conn, interv, "2026-12-05")
    assert etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.BON_ETAT


def test_deux_interventions_en_cloturer_une_laisse_la_maintenance(conn):
    cadre = creer_cadre_minimal(conn)
    premiere = ouvrir_intervention(
        conn, TypeCible.STUDIO, cadre["studio_g1"], "ELECTRICITE", "Prise", "2026-12-01"
    )
    deuxieme = ouvrir_intervention(
        conn, TypeCible.STUDIO, cadre["studio_g1"], "PEINTURE", "Murs", "2026-12-01"
    )
    cloturer_intervention(conn, premiere, "2026-12-03")
    assert (
        etat_propre(conn, TypeCible.STUDIO, cadre["studio_g1"]) == Etat.EN_MAINTENANCE
    )
    cloturer_intervention(conn, deuxieme, "2026-12-04")
    assert etat_propre(conn, TypeCible.STUDIO, cadre["studio_g1"]) == Etat.BON_ETAT


def test_cloturer_ne_touche_pas_une_cible_hors_service(conn):
    cadre = creer_cadre_minimal(conn)
    interv = ouvrir_intervention(
        conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "PLOMBERIE", "Fuite", "2026-12-01"
    )
    from residences.services.etat import changer_etat

    changer_etat(conn, TypeCible.CHAMBRE, cadre["chambre_g3"], Etat.HORS_SERVICE)
    cloturer_intervention(conn, interv, "2026-12-05")
    assert (
        etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.HORS_SERVICE
    )


def test_interventions_en_retard(conn):
    cadre = creer_cadre_minimal(conn)
    ouvrir_intervention(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g3"],
        "PLOMBERIE",
        "Fuite",
        "2026-12-01",
        "2026-12-10",
    )
    assert len(interventions_en_retard(conn, "2026-12-05")) == 0
    assert len(interventions_en_retard(conn, "2026-12-11")) == 1


def test_dates_incoherentes_refusees(conn):
    import pytest

    from residences.erreurs import DonneeInvalideError

    cadre = creer_cadre_minimal(conn)
    with pytest.raises(DonneeInvalideError):
        ouvrir_intervention(
            conn,
            TypeCible.CHAMBRE,
            cadre["chambre_g3"],
            "PLOMBERIE",
            "Fuite",
            "2026-12-10",
            "2026-12-01",
        )
    interv = ouvrir_intervention(
        conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "PLOMBERIE", "Fuite", "2026-12-10"
    )
    with pytest.raises(DonneeInvalideError):
        cloturer_intervention(conn, interv, "2026-12-01")
