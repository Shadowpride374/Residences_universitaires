# Interventions de réparation et d'entretien.
from residences.enums import Etat
from residences.erreurs import DonneeInvalideError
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
    conn,
    type_cible,
    cible_id,
    type_intervention,
    description,
    date_debut,
    date_fin_prevue=None,
):
    """Crée l'intervention et met la cible EN_MAINTENANCE
    (seulement si elle était en BON_ETAT). Renvoie l'id."""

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


def cloturer_intervention(conn, intervention_id, date_fin_reelle):
    """Termine l'intervention. La cible repasse en BON_ETAT, SAUF :
    - s'il reste une autre intervention ouverte sur la même cible ;
    - ou si la cible est HORS_SERVICE."""
    intervention = lire_intervention(conn, intervention_id)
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


def interventions_en_retard(conn, date_ref):
    """Utilisé par le rapport hebdomadaire."""
    return lister_interventions_en_retard(conn, date_ref)
