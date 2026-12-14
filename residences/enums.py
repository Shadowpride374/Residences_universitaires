# residences/enums.py
from enum import Enum

from residences.erreurs import DonneeInvalideError


class Genre(str, Enum):
    GARCONS = "GARCONS"
    FILLES = "FILLES"


class Etat(str, Enum):
    BON_ETAT = "BON_ETAT"
    EN_MAINTENANCE = "EN_MAINTENANCE"
    HORS_SERVICE = "HORS_SERVICE"

class TypeCible(str, Enum):
    BATIMENT = "BATIMENT"
    STUDIO = "STUDIO"
    CHAMBRE = "CHAMBRE"


class StatutResident(str, Enum):
    ACTIF = "ACTIF"
    ANCIEN = "ANCIEN"
    RENVOYE = "RENVOYE"


class MotifFin(str, Enum):
    FIN_NORMALE = "FIN_NORMALE"
    RENVOI = "RENVOI"
    RELOGEMENT = "RELOGEMENT"
    FERMETURE_SANS_SOLUTION = "FERMETURE_SANS_SOLUTION"


class TypeInspection(str, Enum):
    ROUTINE = "ROUTINE"
    ENTREE_SORTIE = "ENTREE_SORTIE"
    SECURITE = "SECURITE"
    SUIVI = "SUIVI"


class Decision(str, Enum):
    GARDER_OUVERTE = "GARDER_OUVERTE"
    METTRE_EN_MAINTENANCE = "METTRE_EN_MAINTENANCE"
    FERMER = "FERMER"


class CauseInspection(str, Enum):
    RESIDENTS = "RESIDENTS"
    INFRASTRUCTURE = "INFRASTRUCTURE"


class CauseRenvoi(str, Enum):
    DEGRADATION = "DEGRADATION"
    COMPORTEMENT = "COMPORTEMENT"
    IMPAYE = "IMPAYE"
    NON_RESPECT_REGLEMENT = "NON_RESPECT_REGLEMENT"
    AUTRE = "AUTRE"


class OrigineRenvoi(str, Enum):
    INSPECTION = "INSPECTION"
    HORS_INSPECTION = "HORS_INSPECTION"


class StatutIntervention(str, Enum):
    OUVERTE = "OUVERTE"
    TERMINEE = "TERMINEE"


def genre_pour_sexe(sexe):
    """'M' -> Genre.GARCONS ; 'F' -> Genre.FILLES ; sinon DonneeInvalideError."""
    if sexe == "M":
        return Genre.GARCONS
    if sexe == "F":
        return Genre.FILLES
    raise DonneeInvalideError(f"Sexe inconnu : {sexe!r} (attendu 'M' ou 'F')")