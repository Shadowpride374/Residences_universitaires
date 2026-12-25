"""Règles d'affectation des chambres."""

import sqlite3
from collections.abc import Collection

from residences.dates import en_date, en_texte, fin_de_couverture
from residences.enums import MotifFin, StatutResident, genre_pour_sexe
from residences.erreurs import (
    CapaciteDepasseeError,
    DonneeInvalideError,
    GenreIncompatibleError,
    LogementIndisponibleError,
    ResidentDejaLogeError,
    exiger_trouve,
)
from residences.repositories.logement_repo import (
    compter_occupants,
    creer_affectation,
    creer_resident,
    lire_affectation_active,
    lire_batiment_de_chambre,
    lire_chambre,
    lister_toutes_les_chambres,
    modifier_statut_resident,
    terminer_affectation,
)
from residences.services.etat import chambre_est_utilisable
from residences.services.paiement import enregistrer_paiement, verifier_nb_mois


def verifier_genre(sexe: str, genre_batiment: str) -> None:
    """Lève GenreIncompatibleError si le sexe ne correspond pas au bâtiment."""
    genre_du_resident = genre_pour_sexe(sexe)
    if genre_du_resident != genre_batiment:
        raise GenreIncompatibleError(
            "Ce bâtiment est réservé aux " + str(genre_batiment)
        )


def verifier_chambre_utilisable(conn: sqlite3.Connection, chambre_id: int) -> None:
    """Lève LogementIndisponibleError si chambre, studio ou bâtiment
    n'est pas en BON_ETAT."""
    if not chambre_est_utilisable(conn, chambre_id):
        raise LogementIndisponibleError(
            "La chambre, son studio ou son bâtiment n'est pas en bon état"
        )


def verifier_capacite(conn: sqlite3.Connection, chambre_id: int) -> None:
    """Lève CapaciteDepasseeError si la chambre est pleine."""
    chambre = exiger_trouve(lire_chambre(conn, chambre_id))
    occupants = compter_occupants(conn, chambre_id)
    if occupants >= chambre.capacite:
        raise CapaciteDepasseeError("La chambre est pleine")


def verifier_resident_libre(conn: sqlite3.Connection, resident_id: int) -> None:
    """Lève ResidentDejaLogeError s'il a déjà une affectation active."""
    if lire_affectation_active(conn, resident_id) is not None:
        raise ResidentDejaLogeError("Ce résident a déjà une chambre")


def chambres_disponibles(
    conn: sqlite3.Connection, genre: str, exclure_chambre_ids: Collection[int] = ()
) -> list[int]:
    """Ids des chambres utilisables, avec au moins une place libre, dans un
    bâtiment du même genre, sans les chambres exclues.
    (Le service de relogement s'en sert.)"""
    resultat = []
    for chambre in lister_toutes_les_chambres(conn):
        if chambre.id in exclure_chambre_ids:
            continue
        batiment = exiger_trouve(lire_batiment_de_chambre(conn, chambre.id))
        if batiment.genre != genre:
            continue
        if not chambre_est_utilisable(conn, chambre.id):
            continue
        if compter_occupants(conn, chambre.id) >= chambre.capacite:
            continue
        resultat.append(chambre.id)
    return resultat


def inscrire_et_affecter(
    conn: sqlite3.Connection,
    donnees_resident: dict[str, str],
    chambre_id: int,
    date_entree: str,
    nb_mois_payes: int,
    date_sortie_prevue: str | None = None,
) -> int:
    """Inscrit un nouveau résident, l'affecte à une chambre et enregistre
    son premier paiement. Renvoie l'id de l'affectation.

    À appeler dans un bloc  with conn:  -> si une règle échoue, rien
    n'est enregistré.

    donnees_resident est un dictionnaire : matricule, nom, prenom, sexe,
    filiere, niveau, telephone (+ champs facultatifs).
    Si date_sortie_prevue est absente, on prend la fin des mois payés.
    """
    # 1) On vérifie TOUT avant d'écrire quoi que ce soit.
    if date_sortie_prevue is not None and date_sortie_prevue < date_entree:
        raise DonneeInvalideError("La sortie prévue précède la date d'entrée")
    batiment = exiger_trouve(lire_batiment_de_chambre(conn, chambre_id))
    verifier_genre(donnees_resident["sexe"], batiment.genre)
    verifier_chambre_utilisable(conn, chambre_id)
    verifier_capacite(conn, chambre_id)
    verifier_nb_mois(nb_mois_payes, True)

    # 2) On écrit.
    resident_id = creer_resident(conn, **donnees_resident)
    if date_sortie_prevue is None:
        fin = fin_de_couverture(en_date(date_entree), nb_mois_payes)
        date_sortie_prevue = en_texte(fin)
    affectation_id = creer_affectation(
        conn, resident_id, chambre_id, date_entree, date_sortie_prevue
    )
    enregistrer_paiement(conn, affectation_id, nb_mois_payes, date_entree)
    return affectation_id


def terminer_sejour(
    conn: sqlite3.Connection, resident_id: int, date_sortie: str
) -> None:
    """Fin normale du séjour : affectation FIN_NORMALE, résident ANCIEN."""
    affectation = lire_affectation_active(conn, resident_id)
    if affectation is None:
        raise ResidentDejaLogeError("Ce résident n'a pas de chambre active")
    if date_sortie < affectation.date_entree:
        raise DonneeInvalideError("La date de sortie précède la date d'entrée")
    terminer_affectation(conn, affectation.id, date_sortie, MotifFin.FIN_NORMALE)
    modifier_statut_resident(conn, resident_id, StatutResident.ANCIEN)
