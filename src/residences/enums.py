"""Listes de valeurs autorisées."""

from enum import StrEnum

from residences.erreurs import DonneeInvalideError


class Genre(StrEnum):
    """Genre d'un bâtiment."""

    GARCONS = "GARCONS"
    FILLES = "FILLES"


class Etat(StrEnum):
    """État d'un logement."""

    BON_ETAT = "BON_ETAT"
    EN_MAINTENANCE = "EN_MAINTENANCE"
    HORS_SERVICE = "HORS_SERVICE"


class TypeCible(StrEnum):
    """Bâtiment, studio ou chambre."""

    BATIMENT = "BATIMENT"
    STUDIO = "STUDIO"
    CHAMBRE = "CHAMBRE"


class StatutResident(StrEnum):
    """Statut d'un résident."""

    ACTIF = "ACTIF"
    ANCIEN = "ANCIEN"
    RENVOYE = "RENVOYE"


class MotifFin(StrEnum):
    """Raison de la fin d'un séjour."""

    FIN_NORMALE = "FIN_NORMALE"
    RENVOI = "RENVOI"
    RELOGEMENT = "RELOGEMENT"
    FERMETURE_SANS_SOLUTION = "FERMETURE_SANS_SOLUTION"


class TypeInspection(StrEnum):
    """Type d'inspection."""

    ROUTINE = "ROUTINE"
    ENTREE_SORTIE = "ENTREE_SORTIE"
    SECURITE = "SECURITE"
    SUIVI = "SUIVI"


class Decision(StrEnum):
    """Décision après une inspection."""

    GARDER_OUVERTE = "GARDER_OUVERTE"
    METTRE_EN_MAINTENANCE = "METTRE_EN_MAINTENANCE"
    FERMER = "FERMER"


class CauseInspection(StrEnum):
    """Cause d'une décision d'inspection."""

    RESIDENTS = "RESIDENTS"
    INFRASTRUCTURE = "INFRASTRUCTURE"


class CauseRenvoi(StrEnum):
    """Cause d'un renvoi."""

    DEGRADATION = "DEGRADATION"
    COMPORTEMENT = "COMPORTEMENT"
    IMPAYE = "IMPAYE"
    NON_RESPECT_REGLEMENT = "NON_RESPECT_REGLEMENT"
    AUTRE = "AUTRE"


class OrigineRenvoi(StrEnum):
    """Origine d'un renvoi."""

    INSPECTION = "INSPECTION"
    HORS_INSPECTION = "HORS_INSPECTION"


class StatutIntervention(StrEnum):
    """Statut d'une intervention."""

    OUVERTE = "OUVERTE"
    TERMINEE = "TERMINEE"


def genre_pour_sexe(sexe: str) -> Genre:
    """'M' -> Genre.GARCONS ; 'F' -> Genre.FILLES ; sinon DonneeInvalideError."""
    if sexe == "M":
        return Genre.GARCONS
    if sexe == "F":
        return Genre.FILLES
    raise DonneeInvalideError(f"Sexe inconnu : {sexe!r} (attendu 'M' ou 'F')")
