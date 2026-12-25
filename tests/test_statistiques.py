from residences.enums import Etat
from residences.repositories.logement_repo import modifier_etat_chambre
from residences.services.statistiques import (
    places_par_situation,
    stats_par_batiment,
    taux_occupation,
    taux_occupation_utilisables,
)
from tests.outils import creer_cadre_minimal, inscrire


def test_base_vide_taux_zero(conn):
    cadre = creer_cadre_minimal(conn)
    assert taux_occupation(conn) == 0.0
    situation = places_par_situation(conn)
    assert situation["occupees"] == 0
    assert situation["libres"] == situation["total"]


def test_une_chambre_pleine(conn):
    cadre = creer_cadre_minimal(conn)
    for _ in range(3):
        inscrire(conn, cadre["chambre_g3"])
    situation = places_par_situation(conn, batiment_id=cadre["bat_g"])
    assert situation["occupees"] == 3
    assert situation["total"] == 14  # 3 + 4 + 3 + 4


def test_chambre_en_maintenance(conn):
    cadre = creer_cadre_minimal(conn)
    modifier_etat_chambre(conn, cadre["chambre_g4"], Etat.EN_MAINTENANCE)
    situation = places_par_situation(conn, batiment_id=cadre["bat_g"])
    assert situation["maintenance"] == 4
    assert situation["libres"] == 10


def test_la_somme_est_toujours_le_total(conn):
    cadre = creer_cadre_minimal(conn)
    inscrire(conn, cadre["chambre_g3"])
    inscrire(conn, cadre["chambre_f4"], "F")
    modifier_etat_chambre(conn, cadre["chambre_g4"], Etat.EN_MAINTENANCE)
    modifier_etat_chambre(conn, cadre["chambre_f3"], Etat.HORS_SERVICE)
    s = places_par_situation(conn)
    assert (
        s["libres"] + s["occupees"] + s["maintenance"] + s["hors_service"] == s["total"]
    )


def test_taux_utilisables_ignore_les_places_indisponibles(conn):
    cadre = creer_cadre_minimal(conn)
    inscrire(conn, cadre["chambre_g3"])
    modifier_etat_chambre(conn, cadre["chambre_g4"], Etat.HORS_SERVICE)
    # bâtiment garçons : 14 places, 4 hors service -> 10 utilisables, 1 occupée
    assert taux_occupation_utilisables(conn, batiment_id=cadre["bat_g"]) == 10.0
    assert taux_occupation(conn, batiment_id=cadre["bat_g"]) == round(100 / 14, 1)


def test_stats_par_batiment(conn):
    cadre = creer_cadre_minimal(conn)
    resultat = stats_par_batiment(conn)
    assert len(resultat) == 2
    assert resultat[0]["nom"] == "G1"
