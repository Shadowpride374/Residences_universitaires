"""Regles de logement : genre, etat de la chambre, capacite.

Chaque fonction verifier_... leve une erreur si la regle n'est pas
respectee. Si tout est bon, elle ne retourne rien.
"""

from residences.erreurs import ErreurMetier
from residences.services.etat import chambre_est_utilisable


def verifier_genre(resident, batiment):
    """Refuse un garcon dans un batiment de filles (et inversement).

    A ADAPTER : j'ai suppose que resident.genre et batiment.genre existent.
    """
    if resident.genre != batiment.genre:
        raise ErreurMetier(
            "Ce batiment n'accueille pas ce genre de resident."
        )


def verifier_chambre_utilisable(chambre, studio, batiment):
    """Refuse si la chambre, son studio ou son batiment n'est pas en bon etat."""
    if not chambre_est_utilisable(chambre, studio, batiment):
        raise ErreurMetier(
            "Cette chambre n'est pas utilisable (chambre, studio ou batiment hors etat)."
        )


def verifier_capacite(chambre, nb_occupants):
    """Refuse si la chambre a deja autant d'occupants que de places.

    A ADAPTER : j'ai suppose que chambre.nb_places existe.
    nb_occupants vient du repository (nombre d'affectations en cours).
    """
    if nb_occupants >= chambre.nb_places:
        raise ErreurMetier("Cette chambre est deja pleine.")