"""Modification des résidents et de leurs séjours."""

import sqlite3
from dataclasses import replace

from residences.erreurs import DonneeInvalideError, ErreurIntrouvable
from residences.repositories.logement_repo import (
    chercher_resident_par_matricule,
    lire_affectation_active,
)
from residences.stockage import Stockage


def modifier_resident(
    stockage: Stockage, matricule: str, changements: dict[str, str]
) -> None:
    """Modifie un résident ; un champ laissé vide garde son ancienne valeur."""
    resident = chercher_resident_par_matricule(stockage.connexion, matricule)
    if resident is None:
        raise ErreurIntrouvable("Résident introuvable")
    remplis = {cle: valeur for cle, valeur in changements.items() if valeur}
    autorises = {"nom", "prenom", "filiere", "niveau", "telephone"}
    if not set(remplis) <= autorises:
        raise DonneeInvalideError("Ce champ ne peut pas être modifié")
    # replace() reconstruit l'objet, ce qui relance les vérifications.
    stockage.enregistrer_resident(replace(resident, **remplis))  # type: ignore[arg-type]


def modifier_sortie_prevue(
    conn: sqlite3.Connection, matricule: str, date_prevue: str
) -> None:
    """Change la date de sortie prévue d'un résident logé."""
    resident = chercher_resident_par_matricule(conn, matricule)
    if resident is None:
        raise ErreurIntrouvable("Résident introuvable")
    affectation = lire_affectation_active(conn, resident.id)
    if affectation is None:
        raise ErreurIntrouvable("Ce résident n'a pas de chambre active")
    if date_prevue < affectation.date_entree:
        raise DonneeInvalideError("La date de sortie précède la date d'entrée")
    conn.execute(
        "UPDATE Affectation SET date_sortie_prevue = ? WHERE id = ?",
        (date_prevue, affectation.id),
    )
