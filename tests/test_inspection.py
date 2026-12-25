# --------------------Importation des fonctions à utiliser------------
import pytest

from residences.enums import (
    CauseInspection,
    CauseRenvoi,
    Decision,
    Etat,
    TypeCible,
    TypeInspection,
)
from residences.erreurs import DonneeInvalideError
from residences.repositories.entretien_repo import (
    derniere_inspection,
    lister_interventions_ouvertes,
)
from residences.repositories.logement_repo import lire_affectation_active, lire_resident
from residences.services.etat import etat_propre
from residences.services.inspection import chambres_a_inspecter, enregistrer_inspection
from tests.outils import creer_cadre_minimal, inscrire

# -------fin importation


def inspecter(
    conn, type_cible, cible_id, decision, cause=None, residents=None, cause_renvoi=None
):

    with conn:
        return enregistrer_inspection(
            conn,
            type_cible,
            cible_id,
            TypeInspection.ROUTINE,
            "2026-11-10",
            "Inspecteur",
            decision,
            cause,
            residents,
            "Observations",
            cause_renvoi,
        )


def test_garder_ouverte(conn):
    cadre = creer_cadre_minimal(conn)
    inspecter(conn, TypeCible.CHAMBRE, cadre["chambre_g3"], Decision.GARDER_OUVERTE)
    assert etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.BON_ETAT
    assert derniere_inspection(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) is not None


def test_fermer_cause_residents(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, _aff_id = inscrire(conn, cadre["chambre_g3"])
    inspecter(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g3"],
        Decision.FERMER,
        CauseInspection.RESIDENTS,
        [resident_id],
        CauseRenvoi.COMPORTEMENT,
    )
    assert (
        etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.HORS_SERVICE
    )
    assert lire_resident(conn, resident_id).statut == "RENVOYE"


def test_maintenance_cause_infrastructure(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, _aff_id = inscrire(conn, cadre["chambre_g3"])
    bilan = inspecter(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g3"],
        Decision.METTRE_EN_MAINTENANCE,
        CauseInspection.INFRASTRUCTURE,
    )
    assert bilan["relogements"] == [(resident_id, "RELOGE")]
    assert (
        etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.EN_MAINTENANCE
    )
    assert len(lister_interventions_ouvertes(conn)) == 1
    assert lire_affectation_active(conn, resident_id).chambre_id != cadre["chambre_g3"]


def test_fermer_cause_infrastructure(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, _aff_id = inscrire(conn, cadre["chambre_g3"])
    bilan = inspecter(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g3"],
        Decision.FERMER,
        CauseInspection.INFRASTRUCTURE,
    )
    assert bilan["relogements"] == [(resident_id, "RELOGE")]
    assert (
        etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g3"]) == Etat.HORS_SERVICE
    )


def test_maintenance_cause_residents_2_sur_4(conn):
    # pour tester cause 2 résidnets sur 4
    cadre = creer_cadre_minimal(conn)
    ids = []
    for _ in range(4):
        resident_id, _aff_id = inscrire(conn, cadre["chambre_g4"])
        ids.append(resident_id)
    inspecter(
        conn,
        TypeCible.CHAMBRE,
        cadre["chambre_g4"],
        Decision.METTRE_EN_MAINTENANCE,
        CauseInspection.RESIDENTS,
        ids[:2],
        CauseRenvoi.DEGRADATION,
    )
    # seuls les 2 désignés sont renvoyés, les 2 autres restent
    assert lire_resident(conn, ids[0]).statut == "RENVOYE"
    assert lire_resident(conn, ids[1]).statut == "RENVOYE"
    assert lire_resident(conn, ids[2]).statut == "ACTIF"
    assert lire_affectation_active(conn, ids[2]) is not None
    assert (
        etat_propre(conn, TypeCible.CHAMBRE, cadre["chambre_g4"]) == Etat.EN_MAINTENANCE
    )
    ligne = conn.execute("SELECT COUNT(*) FROM Remboursement").fetchone()
    assert ligne[0] == 0  # aucun remboursement


def test_fermeture_d_un_studio_entier(conn):
    cadre = creer_cadre_minimal(conn)
    r1, _a1 = inscrire(conn, cadre["chambre_g3"])
    r2, _a2 = inscrire(conn, cadre["chambre_g4"])
    bilan = inspecter(
        conn,
        TypeCible.STUDIO,
        cadre["studio_g1"],
        Decision.FERMER,
        CauseInspection.INFRASTRUCTURE,
    )
    assert len(bilan["relogements"]) == 2
    for resident_id in (r1, r2):
        chambre = lire_affectation_active(conn, resident_id).chambre_id
        assert chambre in (cadre["chambre_g3b"], cadre["chambre_g4b"])


def test_cause_absente_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(DonneeInvalideError):
        inspecter(conn, TypeCible.CHAMBRE, cadre["chambre_g3"], Decision.FERMER)


def test_cause_residents_sans_resident_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(DonneeInvalideError):
        inspecter(
            conn,
            TypeCible.CHAMBRE,
            cadre["chambre_g3"],
            Decision.FERMER,
            CauseInspection.RESIDENTS,
            [],
            CauseRenvoi.DEGRADATION,
        )


def test_chambres_a_inspecter(conn):
    cadre = creer_cadre_minimal(conn)
    assert len(chambres_a_inspecter(conn, "2026-11-10")) == 8  # jamais inspectées
    inspecter(conn, TypeCible.CHAMBRE, cadre["chambre_g3"], Decision.GARDER_OUVERTE)
    assert cadre["chambre_g3"] not in chambres_a_inspecter(conn, "2026-11-20")
    assert cadre["chambre_g3"] in chambres_a_inspecter(conn, "2026-12-20")  # > 30 jours
