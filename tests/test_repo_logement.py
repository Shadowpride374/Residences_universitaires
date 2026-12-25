import pytest

from residences.erreurs import DonneeInvalideError
from residences.repositories.logement_repo import (
    chercher_resident_par_matricule,
    creer_affectation,
    creer_batiment,
    creer_chambre,
    creer_resident,
    creer_studio,
    lier_affectation_suivante,
    lire_batiment,
    lister_chaine_sejour,
    terminer_affectation,
)
from tests.outils import creer_cadre_minimal, nouveau_resident


def test_creer_et_lire_un_batiment(conn):
    batiment_id = creer_batiment(conn, "Z", "FILLES")
    batiment = lire_batiment(conn, batiment_id)
    assert batiment.nom == "Z"
    assert batiment.etat == "BON_ETAT"
    assert lire_batiment(conn, 9999) is None


def test_capacite_5_refusee(conn):
    batiment_id = creer_batiment(conn, "Z", "FILLES")
    studio_id = creer_studio(conn, batiment_id, 1)
    with pytest.raises(DonneeInvalideError):
        creer_chambre(conn, studio_id, 1, 5)


def test_matricule_deja_pris(conn):
    creer_resident(conn, "A1", "Nom", "Prenom", "M", "Info", "L1", "90")
    with pytest.raises(DonneeInvalideError):
        creer_resident(conn, "A1", "Autre", "Autre", "M", "Info", "L1", "91")


def test_champ_facultatif(conn):
    creer_resident(
        conn,
        "A2",
        "Nom",
        "Prenom",
        "F",
        "Info",
        "L1",
        "90",
        lieu_naissance="Ville test",
    )
    resident = chercher_resident_par_matricule(conn, "A2")
    assert resident.lieu_naissance == "Ville test"
    assert resident.photo is None


def test_chaine_de_sejour(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id = nouveau_resident(conn)
    a1 = creer_affectation(conn, resident_id, cadre["chambre_g3"], "2026-10-01")
    terminer_affectation(conn, a1, "2026-11-01", "RELOGEMENT")
    a2 = creer_affectation(conn, resident_id, cadre["chambre_g4"], "2026-11-01")
    lier_affectation_suivante(conn, a1, a2)
    assert lister_chaine_sejour(conn, a1) == [a1, a2]
    assert lister_chaine_sejour(conn, a2) == [a1, a2]
