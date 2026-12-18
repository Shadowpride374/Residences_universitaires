"""données partagées par tous les tests"""
from residences.config import CAPACITES_VALIDES
from residences.erreurs import DonneeInvalideError
from residences.repositories.logement_repo import (
    creer_batiment, creer_studio, creer_chambre, creer_resident)
_compteur = [0]      # pour fabriquer des matricules tous différents


def creer_cadre_minimal(conn):
    """Crée 1 bâtiment de garçons et 1 de filles, 2 studios chacun,
    2 chambres par studio (capacités 3 et 4).
    Renvoie un dictionnaire d'ids"""
    ids = {}
    ids["bat_g"] = creer_batiment(conn, "G1", "GARCONS")
    ids["bat_f"] = creer_batiment(conn, "F1", "FILLES")

    ids["studio_g1"] = creer_studio(conn, ids["bat_g"], 1)
    ids["studio_g2"] = creer_studio(conn, ids["bat_g"], 2)
    ids["studio_f1"] = creer_studio(conn, ids["bat_f"], 3)
    ids["studio_f2"] = creer_studio(conn, ids["bat_f"], 4)

    ids["chambre_g3"] = creer_chambre(conn, ids["studio_g1"], 1, 3)
    ids["chambre_g4"] = creer_chambre(conn, ids["studio_g1"], 2, 4)
    ids["chambre_g3b"] = creer_chambre(conn, ids["studio_g2"], 1, 3)
    ids["chambre_g4b"] = creer_chambre(conn, ids["studio_g2"], 2, 4)
    ids["chambre_f3"] = creer_chambre(conn, ids["studio_f1"], 1, 3)
    ids["chambre_f4"] = creer_chambre(conn, ids["studio_f1"], 2, 4)
    ids["chambre_f3b"] = creer_chambre(conn, ids["studio_f2"], 1, 3)
    ids["chambre_f4b"] = creer_chambre(conn, ids["studio_f2"], 2, 4)
    return ids


def nouveau_matricule():
    _compteur[0] = _compteur[0] + 1
    return "M" + str(1000 + _compteur[0])


def nouveau_resident(conn, sexe="M", matricule=None):
    """Crée un résident avec des valeurs par défaut. Renvoie son id."""
    if matricule is None:
        matricule = nouveau_matricule()
    return creer_resident(conn, matricule, "Nom" + matricule, "Prenom",
                          sexe, "Informatique", "L2", "90000000")


def inscrire(conn, chambre_id, sexe="M", date_entree="2026-10-01", nb_mois=3):
    """Inscrit un nouveau résident dans la chambre.
    Renvoie (resident_id, affectation_id)."""
    from residences.services.affectation import inscrire_et_affecter
    donnees = {
        "matricule": nouveau_matricule(), "nom": "Test", "prenom": "Resident",
        "sexe": sexe, "filiere": "Informatique", "niveau": "L2",
        "telephone": "90000000",
    }
    affectation_id = inscrire_et_affecter(
        conn, donnees, chambre_id, date_entree, nb_mois)
    # on retrouve le résident grâce à l'affectation
    ligne = conn.execute(
        "SELECT resident_id FROM Affectation WHERE id = ?",
        (affectation_id,)).fetchone()
    return ligne["resident_id"], affectation_id
