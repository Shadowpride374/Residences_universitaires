"""Interventions de réparation et d'entretien."""

import sqlite3

from residences.dates import en_date, en_texte
from residences.enums import Etat, TypeCible
from residences.erreurs import DonneeInvalideError, exiger_trouve
from residences.models.entretien import Intervention
from residences.repositories.entretien_repo import (
    cible_de_intervention,
    creer_intervention,
    lire_intervention,
    lister_interventions_en_retard,
    lister_interventions_ouvertes,
    terminer_intervention,
)
from residences.services.etat import changer_etat, etat_propre


def ouvrir_intervention(
    conn: sqlite3.Connection,
    type_cible: TypeCible,
    cible_id: int,
    type_intervention: str,
    description: str | None,
    date_debut: str,
    date_fin_prevue: str | None = None,
) -> int:
    """Crée l'intervention, met la cible en maintenance et renvoie l'id."""
    try:
        date_debut = en_texte(en_date(date_debut))
        if date_fin_prevue is not None:
            date_fin_prevue = en_texte(en_date(date_fin_prevue))
    except ValueError as erreur:
        raise DonneeInvalideError("Date invalide (AAAA-MM-JJ)") from erreur
    if date_fin_prevue is not None and date_fin_prevue < date_debut:
        raise DonneeInvalideError("La fin prévue précède la date de début")

    intervention_id = creer_intervention(
        conn,
        type_cible,
        cible_id,
        type_intervention,
        description,
        date_debut,
        date_fin_prevue,
    )

    if etat_propre(conn, type_cible, cible_id) == Etat.BON_ETAT:
        changer_etat(conn, type_cible, cible_id, Etat.EN_MAINTENANCE)
    return intervention_id


def cloturer_intervention(
    conn: sqlite3.Connection, intervention_id: int, date_fin_reelle: str
) -> None:
    """Termine l'intervention et remet la cible en bon état si possible."""
    intervention = exiger_trouve(lire_intervention(conn, intervention_id))
    if date_fin_reelle < intervention.date_debut:
        raise DonneeInvalideError("La date de fin précède la date de début")
    type_cible, cible_id = cible_de_intervention(intervention)

    terminer_intervention(conn, intervention_id, date_fin_reelle)

    autres = lister_interventions_ouvertes(conn, type_cible, cible_id)
    if len(autres) > 0:
        return  # il reste du travail : on laisse en maintenance
    if etat_propre(conn, type_cible, cible_id) == Etat.HORS_SERVICE:
        return  # fermée : ce n'est pas une simple réparation
    changer_etat(conn, type_cible, cible_id, Etat.BON_ETAT)


def interventions_en_retard(
    conn: sqlite3.Connection, date_ref: str
) -> list[Intervention]:
    """Liste les interventions en retard, pour le rapport hebdomadaire."""
    return lister_interventions_en_retard(conn, date_ref)
