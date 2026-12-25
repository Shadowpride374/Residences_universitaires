"""Renvoi d'un résident."""

import sqlite3

from residences.enums import CauseRenvoi, MotifFin, OrigineRenvoi, StatutResident
from residences.erreurs import DonneeInvalideError
from residences.repositories.entretien_repo import creer_renvoi
from residences.repositories.logement_repo import (
    lire_affectation_active,
    modifier_statut_resident,
    terminer_affectation,
)


def verifier_cause_renvoi(cause: str, description: str | None) -> None:
    """La description est obligatoire quand la cause est AUTRE."""
    if cause == CauseRenvoi.AUTRE and not (description or "").strip():
        raise DonneeInvalideError("Cause AUTRE : la description est obligatoire")


def renvoyer_resident(
    conn: sqlite3.Connection,
    resident_id: int,
    cause: str,
    description: str | None,
    date: str,
    decide_par: str,
    inspection_id: int | None = None,
) -> int:
    """Renvoie un résident et termine son séjour."""
    verifier_cause_renvoi(cause, description)
    affectation = lire_affectation_active(conn, resident_id)
    if affectation is None:
        raise DonneeInvalideError("Ce résident n'a pas d'affectation active")

    if date < affectation.date_entree:
        raise DonneeInvalideError("La date de renvoi précède la date d'entrée")
    # 3) on termine l'affectation avec le motif RENVOI
    terminer_affectation(conn, affectation.id, date, MotifFin.RENVOI)

    # 4) le statut du résident devient RENVOYE
    modifier_statut_resident(conn, resident_id, StatutResident.RENVOYE)

    # 5) on enregistre le renvoi
    if inspection_id is None:
        origine = OrigineRenvoi.HORS_INSPECTION
    else:
        origine = OrigineRenvoi.INSPECTION
    return creer_renvoi(
        conn,
        resident_id,
        affectation.id,
        date,
        cause,
        description,
        decide_par,
        origine,
        inspection_id,
    )
