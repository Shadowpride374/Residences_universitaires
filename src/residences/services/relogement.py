"""Relogement des résidents."""

import sqlite3
from collections.abc import Collection

from residences.enums import MotifFin, StatutResident, TypeCible, genre_pour_sexe
from residences.erreurs import DonneeInvalideError, exiger_trouve
from residences.repositories.logement_repo import (
    creer_affectation,
    lier_affectation_suivante,
    lire_affectation_active,
    lire_resident,
    lister_affectations_actives_chambre,
    modifier_statut_resident,
    terminer_affectation,
)
from residences.services.affectation import chambres_disponibles
from residences.services.etat import chambres_de_cible
from residences.services.remboursement import rembourser


def residents_concernes(
    conn: sqlite3.Connection, type_cible: TypeCible, cible_id: int
) -> list[int]:
    """Liste les résidents qui ont une affectation active dans la cible."""
    ids = []
    for chambre_id in chambres_de_cible(conn, type_cible, cible_id):
        for affectation in lister_affectations_actives_chambre(conn, chambre_id):
            ids.append(affectation.resident_id)
    return ids


def trouver_chambre_relogement(
    conn: sqlite3.Connection, resident_id: int, chambres_exclues: Collection[int]
) -> int | None:
    """Cherche une chambre libre du même genre ; renvoie son id ou None."""
    resident = exiger_trouve(lire_resident(conn, resident_id))
    genre = genre_pour_sexe(resident.sexe)
    libres = chambres_disponibles(conn, genre, chambres_exclues)
    if len(libres) == 0:
        return None
    return libres[0]


def reloger_resident(
    conn: sqlite3.Connection,
    resident_id: int,
    date: str,
    chambres_exclues: Collection[int],
) -> str:
    """Reloge le résident, ou le rembourse si aucune chambre n'est libre."""
    ancienne = exiger_trouve(lire_affectation_active(conn, resident_id))
    if date < ancienne.date_entree:
        raise DonneeInvalideError("La date précède la date d'entrée du résident")
    nouvelle_chambre = trouver_chambre_relogement(conn, resident_id, chambres_exclues)

    if nouvelle_chambre is not None:
        # On termine l'ancienne, puis on crée la nouvelle sans nouveau paiement.
        terminer_affectation(conn, ancienne.id, date, MotifFin.RELOGEMENT)
        date_prevue = ancienne.date_sortie_prevue
        if date_prevue is not None and date_prevue < date:
            date_prevue = None
        nouvelle_id = creer_affectation(
            conn, resident_id, nouvelle_chambre, date, date_prevue
        )
        lier_affectation_suivante(conn, ancienne.id, nouvelle_id)
        return "RELOGE"

    # Aucune chambre libre : on termine l'affectation et on rembourse.
    terminer_affectation(conn, ancienne.id, date, MotifFin.FERMETURE_SANS_SOLUTION)
    rembourser(conn, ancienne.id, date, "Fermeture sans solution de relogement")
    modifier_statut_resident(conn, resident_id, StatutResident.ANCIEN)
    return "REMBOURSE"


def traiter_fermeture(
    conn: sqlite3.Connection, type_cible: TypeCible, cible_id: int, date: str
) -> list[tuple[int, str]]:
    """Reloge tous les résidents de la cible et renvoie le bilan."""
    exclues = chambres_de_cible(conn, type_cible, cible_id)
    residents = residents_concernes(conn, type_cible, cible_id)

    bilan = []
    for resident_id in residents:
        resultat = reloger_resident(conn, resident_id, date, exclues)
        bilan.append((resident_id, resultat))
    return bilan
