
"""Regles de logement : genre, etat de la chambre, capacite et inscription.

Chaque fonction verifier_... leve une erreur si la regle n'est pas
respectee. Si tout est bon, elle ne retourne rien.
"""

from residences.config import PRIX_MENSUEL
from residences.enums import genre_pour_sexe
from residences.erreurs import ErreurMetier
from residences.repositories import logement_repo
from residences.services.etat import chambre_est_utilisable
from residences.services.paiement import calculer_montant, verifier_nb_mois


def verifier_genre(sexe, batiment):
    """Refuse un garcon dans un batiment de filles (et inversement).

    sexe : 'M' ou 'F' (le sexe du resident).
    """
    if genre_pour_sexe(sexe) != batiment.genre:
        raise ErreurMetier("Ce batiment n'accueille pas ce genre de resident.")


def verifier_chambre_utilisable(conn, chambre_id):
    """Refuse si la chambre, son studio ou son batiment n'est pas en bon etat."""
    if not chambre_est_utilisable(conn, chambre_id):
        raise ErreurMetier(
            "Cette chambre n'est pas utilisable (chambre, studio ou batiment hors etat)."
        )


def verifier_capacite(chambre, nb_occupants):
    """Refuse si la chambre a deja autant d'occupants que de places."""
    if nb_occupants >= chambre.capacite:
        raise ErreurMetier("Cette chambre est deja pleine.")


def chambres_disponibles(conn, genre):
    """Liste les chambres utilisables, avec une place libre, du bon genre."""
    resultat = []
    for chambre in logement_repo.lister_toutes_les_chambres(conn):
        batiment = logement_repo.lire_batiment_de_chambre(conn, chambre.id)
        if batiment.genre != genre:
            continue
        if not chambre_est_utilisable(conn, chambre.id):
            continue
        nb_occupants = logement_repo.compter_occupants(conn, chambre.id)
        if nb_occupants >= chambre.capacite:
            continue
        resultat.append(chambre)
    return resultat


def inscrire_et_affecter(conn, donnees, chambre_id, date_entree, nb_mois):
    """Inscrit un resident, l'affecte a une chambre et enregistre son 1er paiement.

    donnees : dictionnaire avec matricule, nom, prenom, sexe, filiere,
    niveau, telephone.
    Toutes les regles sont verifiees AVANT la premiere ecriture : si l'une
    echoue, une erreur est levee et rien n'est enregistre.
    Renvoie l'id de l'affectation.
    """
    chambre = logement_repo.lire_chambre(conn, chambre_id)
    if chambre is None:
        raise ErreurMetier("Chambre introuvable.")
    batiment = logement_repo.lire_batiment_de_chambre(conn, chambre_id)

    verifier_genre(donnees["sexe"], batiment)
    verifier_chambre_utilisable(conn, chambre_id)
    nb_occupants = logement_repo.compter_occupants(conn, chambre_id)
    verifier_capacite(chambre, nb_occupants)
    verifier_nb_mois(nb_mois, True)

    resident_id = logement_repo.creer_resident(conn, **donnees)
    affectation_id = logement_repo.creer_affectation(
        conn, resident_id, chambre_id, date_entree
    )
    montant = calculer_montant(nb_mois, PRIX_MENSUEL)
    logement_repo.creer_paiement(conn, affectation_id, date_entree, nb_mois, montant)
    return affectation_id
