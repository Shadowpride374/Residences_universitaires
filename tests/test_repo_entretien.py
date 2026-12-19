import sqlite3

import pytest

from residences.enums import TypeCible
from residences.repositories.entretien_repo import (
    creer_intervention, lire_intervention, terminer_intervention,
    lister_interventions_ouvertes, creer_inspection, derniere_inspection,
    creer_renvoi, lister_renvois_resident, creer_remboursement,
    lister_remboursements)
from tests.outils import creer_cadre_minimal, nouveau_resident

def test_creer_et_terminer_une_intervention(conn):
    cadre = creer_cadre_minimal(conn)
    interv_id = creer_intervention(conn, TypeCible.CHAMBRE, cadre["chambre_g3"],
                                   "PLOMBERIE", "Fuite", "2026-12-01")
    interv = lire_intervention(conn, interv_id)
    assert interv.statut == "OUVERTE"
    assert interv.chambre_id == cadre["chambre_g3"]
    assert interv.batiment_id is None
    terminer_intervention(conn, interv_id, "2026-12-03")
    assert lire_intervention(conn, interv_id).statut == "TERMINEE"
    assert lister_interventions_ouvertes(conn) == []
