from residences.enums import Etat, TypeCible
from residences.services.entretien import (
    ouvrir_intervention, cloturer_intervention, interventions_en_retard)
from residences.services.etat import etat_propre
from tests.outils import creer_cadre_minimal

def test_ouvrir_met_en_maintenance(conn):
    cadre = creer_cadre_minimal(conn)
    ouvrir_intervention(conn, TypeCible.CHAMBRE, cadre["chambre_g3"],
                        "PLOMBERIE", "Fuite", "2026-12-01")
    assert etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.EN_MAINTENANCE


def test_cloturer_remet_en_bon_etat(conn):
    cadre = creer_cadre_minimal(conn)
    interv = ouvrir_intervention(conn, TypeCible.CHAMBRE, cadre["chambre_g3"],
                                 "PLOMBERIE", "Fuite", "2026-12-01")
    cloturer_intervention(conn, interv, "2026-12-05")
    assert etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.BON_ETAT