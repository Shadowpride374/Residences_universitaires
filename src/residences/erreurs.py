"""Erreurs de l'application."""


class ErreurMetier(Exception):
    """Classe mere de toutes les erreurs de regles de gestion."""


# --- Erreurs de logement (version GitHub) ---


class GenreIncompatibleError(ErreurMetier):
    """Le sexe du resident ne correspond pas au genre du batiment."""


class LogementIndisponibleError(ErreurMetier):
    """La chambre, son studio ou son batiment n'est pas en BON_ETAT."""


class CapaciteDepasseeError(ErreurMetier):
    """La chambre a deja autant d'occupants que sa capacite."""


class PaiementInsuffisantError(ErreurMetier):
    """Moins de mois payes que le minimum (3 a l'entree, 1 ensuite)."""


class ResidentDejaLogeError(ErreurMetier):
    """Le resident a deja une affectation active."""


class DonneeInvalideError(ErreurMetier):
    """Valeur interdite (capacite 5, sexe inconnu, cause absente...)."""


# --- Erreurs de saisie et de recherche (service paiement) ---


class ErreurValidation(ErreurMetier):
    """Une donnee saisie est invalide (vide, mauvais format...)."""


class ErreurIntrouvable(ErreurMetier):
    """Un element demande n'existe pas (resident, chambre...)."""


def exiger_trouve[T](objet: T | None) -> T:
    """Renvoie l'objet, ou lève ErreurIntrouvable s'il n'existe pas."""
    if objet is None:
        raise ErreurIntrouvable("Élément introuvable")
    return objet
