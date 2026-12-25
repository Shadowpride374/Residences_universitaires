from enum import StrEnum

from residences.erreurs import DonneeInvalideError


class Genre(StrEnum):
    GARCONS = "GARCONS"
    FILLES = "FILLES"


class Etat(StrEnum):
    BON_ETAT = "BON_ETAT"
    EN_MAINTENANCE = "EN_MAINTENANCE"
    HORS_SERVICE = "HORS_SERVICE"


class TypeCible(StrEnum):
    BATIMENT = "BATIMENT"
    STUDIO = "STUDIO"
    CHAMBRE = "CHAMBRE"


class StatutResident(StrEnum):
    ACTIF = "ACTIF"
    ANCIEN = "ANCIEN"
    RENVOYE = "RENVOYE"


class MotifFin(StrEnum):
    FIN_NORMALE = "FIN_NORMALE"
    RENVOI = "RENVOI"
    RELOGEMENT = "RELOGEMENT"
    FERMETURE_SANS_SOLUTION = "FERMETURE_SANS_SOLUTION"


class TypeInspection(StrEnum):
    ROUTINE = "ROUTINE"
    ENTREE_SORTIE = "ENTREE_SORTIE"
    SECURITE = "SECURITE"
    SUIVI = "SUIVI"


class Decision(StrEnum):
    GARDER_OUVERTE = "GARDER_OUVERTE"
    METTRE_EN_MAINTENANCE = "METTRE_EN_MAINTENANCE"
    FERMER = "FERMER"


class CauseInspection(StrEnum):
    RESIDENTS = "RESIDENTS"
    INFRASTRUCTURE = "INFRASTRUCTURE"


class CauseRenvoi(StrEnum):
    DEGRADATION = "DEGRADATION"
    COMPORTEMENT = "COMPORTEMENT"
    IMPAYE = "IMPAYE"
    NON_RESPECT_REGLEMENT = "NON_RESPECT_REGLEMENT"
    AUTRE = "AUTRE"


class OrigineRenvoi(StrEnum):
    INSPECTION = "INSPECTION"
    HORS_INSPECTION = "HORS_INSPECTION"


class StatutIntervention(StrEnum):
    OUVERTE = "OUVERTE"
    TERMINEE = "TERMINEE"


def genre_pour_sexe(sexe):
    """'M' -> Genre.GARCONS ; 'F' -> Genre.FILLES ; sinon DonneeInvalideError."""
    if sexe == "M":
        return Genre.GARCONS
    if sexe == "F":
        return Genre.FILLES
    raise DonneeInvalideError(f"Sexe inconnu : {sexe!r} (attendu 'M' ou 'F')")
