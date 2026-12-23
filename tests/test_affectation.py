
import pytest

from residences.enums import Etat, Genre
from residences.erreurs import (
    GenreIncompatibleError, LogementIndisponibleError, CapaciteDepasseeError,
    ResidentDejaLogeError, PaiementInsuffisantError)
from residences.repositories.logement_repo import (
    chercher_resident_par_matricule, modifier_etat_chambre,
    modifier_etat_studio, modifier_etat_batiment)
from residences.services.affectation import (
    inscrire_et_affecter, verifier_resident_libre, chambres_disponibles,
    terminer_sejour)
from tests.outils import creer_cadre_minimal, inscrire


def donnees(matricule, sexe="M"):
    return {"matricule": matricule, "nom": "Dupont", "prenom": "Jean",
            "sexe": sexe, "filiere": "Info", "niveau": "L1",
            "telephone": "90000000"}


def test_garcon_dans_batiment_de_filles_refuse(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(GenreIncompatibleError):
        with conn:
            inscrire_et_affecter(conn, donnees("X1", "M"), cadre["chambre_f3"],
                                 "2026-10-01", 3)
    # rien n'a été enregistré : le résident n'existe pas
    assert chercher_resident_par_matricule(conn, "X1") is None


def test_chambre_en_maintenance_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    modifier_etat_chambre(conn, cadre["chambre_g3"], Etat.EN_MAINTENANCE)
    with pytest.raises(LogementIndisponibleError):
        inscrire_et_affecter(conn, donnees("X2"), cadre["chambre_g3"],
                             "2026-10-01", 3)


def test_studio_ou_batiment_en_maintenance_refuse(conn):
    cadre = creer_cadre_minimal(conn)
    modifier_etat_studio(conn, cadre["studio_g1"], Etat.EN_MAINTENANCE)
    with pytest.raises(LogementIndisponibleError):
        inscrire_et_affecter(conn, donnees("X3"), cadre["chambre_g4"],
                             "2026-10-01", 3)
    modifier_etat_studio(conn, cadre["studio_g1"], Etat.BON_ETAT)
    modifier_etat_batiment(conn, cadre["bat_g"], Etat.EN_MAINTENANCE)
    with pytest.raises(LogementIndisponibleError):
        inscrire_et_affecter(conn, donnees("X4"), cadre["chambre_g4"],
                             "2026-10-01", 3)


def test_chambre_de_3_pleine_refusee(conn):
    cadre = creer_cadre_minimal(conn)
    for _ in range(3):
        inscrire(conn, cadre["chambre_g3"])
    with pytest.raises(CapaciteDepasseeError):
        inscrire_et_affecter(conn, donnees("X5"), cadre["chambre_g3"],
                             "2026-10-01", 3)


def test_resident_deja_loge_refuse(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"])
    with pytest.raises(ResidentDejaLogeError):
        verifier_resident_libre(conn, resident_id)


def test_premier_paiement_trop_petit_refuse(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(PaiementInsuffisantError):
        inscrire_et_affecter(conn, donnees("X6"), cadre["chambre_g3"],
                             "2026-10-01", 2)
    assert chercher_resident_par_matricule(conn, "X6") is None


def test_chambres_disponibles_respecte_le_genre(conn):
    cadre = creer_cadre_minimal(conn)
    libres_garcons = chambres_disponibles(conn, Genre.GARCONS)
    libres_filles = chambres_disponibles(conn, Genre.FILLES)
    assert cadre["chambre_g3"] in libres_garcons
    assert cadre["chambre_f3"] not in libres_garcons
    assert cadre["chambre_f3"] in libres_filles


def test_chambres_disponibles_sans_chambre_pleine_ni_exclue(conn):
    cadre = creer_cadre_minimal(conn)
    for _ in range(3):
        inscrire(conn, cadre["chambre_g3"])
    libres = chambres_disponibles(conn, Genre.GARCONS,
                                  [cadre["chambre_g4"]])
    assert cadre["chambre_g3"] not in libres      # pleine
    assert cadre["chambre_g4"] not in libres      # exclue
    assert cadre["chambre_g3b"] in libres


def test_fin_de_sejour(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"])
    terminer_sejour(conn, resident_id, "2026-12-31")
    ligne = conn.execute("SELECT statut FROM resident WHERE id = ?",
                         (resident_id,)).fetchone()
    assert ligne["statut"] == "ANCIEN"
    ligne = conn.execute("SELECT motif_fin FROM affectation WHERE id = ?",
                         (aff_id,)).fetchone()
    assert ligne["motif_fin"] == "FIN_NORMALE"


def test_dates_incoherentes_refusees(conn):
    from residences.erreurs import DonneeInvalideError
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(DonneeInvalideError):
        inscrire_et_affecter(conn, donnees("X7"), cadre["chambre_g3"],
                             "2026-10-01", 3, "2026-09-01")
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 3)
    with pytest.raises(DonneeInvalideError):
        terminer_sejour(conn, resident_id, "2026-09-01")
