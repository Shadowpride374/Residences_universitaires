"""Statistiques : places par situation et taux d'occupation.

On compte en PLACES (pas en chambres). Une chambre en maintenance compte
toutes ses places dans "maintenance", meme si elle a des occupants.
La somme des quatre categories donne toujours le total des places.
"""

from residences.enums import Etat
from residences.repositories import logement_repo
from residences.services.etat import etat_effectif_chambre


def places_par_situation(conn):
    """Compte les places libres, occupees, en maintenance et hors service."""
    resultat = {"libres": 0, "occupees": 0, "maintenance": 0, "hors_service": 0}
    for chambre in logement_repo.lister_toutes_les_chambres(conn):
        etat = etat_effectif_chambre(conn, chambre.id)
        if etat == Etat.HORS_SERVICE:
            resultat["hors_service"] = resultat["hors_service"] + chambre.capacite
        elif etat == Etat.EN_MAINTENANCE:
            resultat["maintenance"] = resultat["maintenance"] + chambre.capacite
        else:
            nb_occupants = logement_repo.compter_occupants(conn, chambre.id)
            resultat["occupees"] = resultat["occupees"] + nb_occupants
            resultat["libres"] = resultat["libres"] + chambre.capacite - nb_occupants
    return resultat


def taux_occupation(conn):
    """Places occupees divisees par toutes les places, en pourcentage."""
    situation = places_par_situation(conn)
    total = 0
    for nombre in situation.values():
        total = total + nombre
    if total == 0:
        return 0.0
    return round(situation["occupees"] * 100 / total, 1)
