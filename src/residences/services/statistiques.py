# residences/services/statistiques.py
from residences.enums import Etat, Genre
from residences.repositories.logement_repo import (
    lister_toutes_les_chambres, lire_batiment_de_chambre, compter_occupants,
    lister_batiments, lister_residents_actifs)
from residences.services.etat import etat_effectif_chambre


def places_par_situation(conn, batiment_id=None, genre=None):
    """Renvoie un dictionnaire de places :
    libres, occupees, maintenance, hors_service, total.
    On peut limiter à un bâtiment et/ou à un genre."""
    libres = 0
    occupees = 0
    maintenance = 0
    hors_service = 0

    for chambre in lister_toutes_les_chambres(conn):
        batiment = lire_batiment_de_chambre(conn, chambre.id)
        if batiment_id is not None and batiment.id != batiment_id:
            continue
        if genre is not None and batiment.genre != genre:
            continue

        etat = etat_effectif_chambre(conn, chambre.id)
        if etat == Etat.BON_ETAT:
            occupants = compter_occupants(conn, chambre.id)
            occupees = occupees + occupants
            libres = libres + (chambre.capacite - occupants)
        elif etat == Etat.EN_MAINTENANCE:
            maintenance = maintenance + chambre.capacite
        else:
            hors_service = hors_service + chambre.capacite

    total = libres + occupees + maintenance + hors_service
    return {"libres": libres, "occupees": occupees, "maintenance": maintenance,
            "hors_service": hors_service, "total": total}


def taux_occupation(conn, batiment_id=None, genre=None):
    """Pourcentage : places occupées / TOUTES les places (0 à 100)."""
    situation = places_par_situation(conn, batiment_id, genre)
    if situation["total"] == 0:
        return 0.0
    return round(100 * situation["occupees"] / situation["total"], 1)


def taux_occupation_utilisables(conn, batiment_id=None, genre=None):
    """Pourcentage : occupées / (libres + occupées), sans les places
    indisponibles (maintenance et hors service)."""
    situation = places_par_situation(conn, batiment_id, genre)
    utilisables = situation["libres"] + situation["occupees"]
    if utilisables == 0:
        return 0.0
    return round(100 * situation["occupees"] / utilisables, 1)


def stats_par_batiment(conn):
    """Liste de dictionnaires : nom, genre, situation, taux."""
    resultat = []
    for batiment in lister_batiments(conn):
        resultat.append({
            "nom": batiment.nom,
            "genre": batiment.genre,
            "situation": places_par_situation(conn, batiment_id=batiment.id),
            "taux": taux_occupation(conn, batiment_id=batiment.id),
        })
    return resultat


def stats_par_genre(conn):
    """Mêmes chiffres, regroupés : un dictionnaire par genre."""
    resultat = {}
    for genre in (Genre.GARCONS, Genre.FILLES):
        resultat[genre.value] = {
            "situation": places_par_situation(conn, genre=genre),
            "taux": taux_occupation(conn, genre=genre),
        }
    return resultat


def nombre_residents_actifs(conn):
    return len(lister_residents_actifs(conn))