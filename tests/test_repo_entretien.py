import sqlite3

import pytest

from residences.enums import TypeCible
from residences.repositories.entretien_repo import (
    creer_inspection,
    creer_intervention,
    creer_remboursement,
    creer_renvoi,
    derniere_inspection,
    lire_intervention,
    lister_interventions_ouvertes,
    lister_remboursements,
    lister_renvois_resident,
    terminer_intervention,
)
from tests.outils import creer_cadre_minimal, nouveau_resident


def test_creer_et_terminer_une_intervention(conn):
    cadre = creer_cadre_minimal(conn)
    interv_id = creer_intervention(
        conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "PLOMBERIE", "Fuite", "2026-12-01"
    )
    interv = lire_intervention(conn, interv_id)
    assert interv.statut == "OUVERTE"
    assert interv.chambre_id == cadre["chambre_g3"]
    assert interv.batiment_id is None
    terminer_intervention(conn, interv_id, "2026-12-03")
    assert lire_intervention(conn, interv_id).statut == "TERMINEE"
    assert lister_interventions_ouvertes(conn) == []


def test_lister_les_interventions_d_une_seule_cible(conn):
    cadre = creer_cadre_minimal(conn)
    creer_intervention(
        conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "A", "x", "2026-12-01"
    )
    creer_intervention(
        conn, TypeCible.STUDIO, cadre["studio_g2"], "B", "y", "2026-12-01"
    )
    assert len(lister_interventions_ouvertes(conn)) == 2
    assert (
        len(lister_interventions_ouvertes(conn, TypeCible.STUDIO, cadre["studio_g2"]))
        == 1
    )


def test_inspection_refuse_0_ou_2_cibles(conn):
    cadre = creer_cadre_minimal(conn)
    requete = (
        "INSERT INTO Inspection (batiment_id, studio_id, chambre_id, "
        "type, date_inspection, inspecteur, decision) "
        "VALUES (?, ?, ?, 'ROUTINE', '2026-12-01', 'Insp', 'GARDER_OUVERTE')"
    )
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(requete, (None, None, None))  # 0 cible
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(requete, (cadre["bat_g"], cadre["studio_g1"], None))  # 2 cibles


def test_derniere_inspection(conn):
    cadre = creer_cadre_minimal(conn)
    assert derniere_inspection(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) is None
    creer_inspection(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g3"],
        "ROUTINE",
        "2026-11-01",
        "Insp",
        "GARDER_OUVERTE",
        None,
        "",
    )
    creer_inspection(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g3"],
        "SUIVI",
        "2026-12-01",
        "Insp",
        "GARDER_OUVERTE",
        None,
        "",
    )
    derniere = derniere_inspection(conn, TypeCible.CHAMBRE, cadre["chambre_g3"])
    assert derniere.date_inspection == "2026-12-01"


def test_remboursement_et_renvoi_dans_la_base(conn):
    from residences.repositories.logement_repo import creer_affectation

    cadre = creer_cadre_minimal(conn)
    resident_id = nouveau_resident(conn)
    aff_id = creer_affectation(conn, resident_id, cadre["chambre_g3"], "2026-10-01")
    creer_remboursement(conn, aff_id, 20000, "2026-12-01", "Test")
    assert lister_remboursements(conn, aff_id)[0].montant == 20000
    creer_renvoi(
        conn,
        resident_id,
        aff_id,
        "2026-12-01",
        "COMPORTEMENT",
        "x",
        "Directeur",
        "HORS_INSPECTION",
    )
    assert len(lister_renvois_resident(conn, resident_id)) == 1
