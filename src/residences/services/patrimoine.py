"""Ajout et modification des bâtiments, studios et chambres."""

import sqlite3

from residences.config import CAPACITES_VALIDES
from residences.erreurs import (
    CapaciteDepasseeError,
    DonneeInvalideError,
    ErreurIntrouvable,
)
from residences.repositories.logement_repo import (
    chercher_studio_par_numero,
    compter_occupants,
    creer_batiment,
    creer_chambre,
    creer_studio,
    lire_batiment,
    lire_chambre,
    lister_batiments,
)


def _verifier_nom(conn: sqlite3.Connection, nom: str) -> None:
    """Refuse un nom de bâtiment vide ou déjà utilisé."""
    if not nom.strip():
        raise DonneeInvalideError("Le nom du bâtiment est obligatoire")
    if any(b.nom.lower() == nom.strip().lower() for b in lister_batiments(conn)):
        raise DonneeInvalideError(f"Le bâtiment {nom} existe déjà")


def ajouter_batiment(conn: sqlite3.Connection, nom: str, genre: str) -> int:
    """Ajoute un bâtiment et renvoie son id."""
    _verifier_nom(conn, nom)
    return creer_batiment(conn, nom.strip(), genre)


def renommer_batiment(conn: sqlite3.Connection, batiment_id: int, nom: str) -> None:
    """Change le nom d'un bâtiment."""
    if lire_batiment(conn, batiment_id) is None:
        raise ErreurIntrouvable("Bâtiment introuvable")
    _verifier_nom(conn, nom)
    conn.execute("UPDATE Batiment SET nom = ? WHERE id = ?", (nom.strip(), batiment_id))


def ajouter_studio(
    conn: sqlite3.Connection, batiment_id: int, numero: int, capacites: list[int]
) -> int:
    """Ajoute un studio et ses chambres, et renvoie l'id du studio."""
    if numero < 1 or chercher_studio_par_numero(conn, numero) is not None:
        raise DonneeInvalideError(f"Numéro de studio invalide ou déjà pris : {numero}")
    studio_id = creer_studio(conn, batiment_id, numero)
    for numero_chambre, capacite in enumerate(capacites, start=1):
        creer_chambre(conn, studio_id, numero_chambre, capacite)
    return studio_id


def modifier_capacite(conn: sqlite3.Connection, chambre_id: int, capacite: int) -> None:
    """Change la capacité sans descendre sous le nombre d'occupants."""
    if lire_chambre(conn, chambre_id) is None:
        raise ErreurIntrouvable("Chambre introuvable")
    if capacite not in CAPACITES_VALIDES:
        raise DonneeInvalideError("La capacité doit être 3 ou 4")
    if capacite < compter_occupants(conn, chambre_id):
        raise CapaciteDepasseeError("Il y a plus d'occupants que cette capacité")
    conn.execute("UPDATE Chambre SET capacite = ? WHERE id = ?", (capacite, chambre_id))
