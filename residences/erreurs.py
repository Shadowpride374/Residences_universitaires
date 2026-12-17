class ErreurMetier(Exception):
    """Classe mère de toutes les erreurs de règles de gestion."""
class GenreIncompatibleError(ErreurMetier):
    """Le sexe du résident ne correspond pas au genre du bâtiment."""
class LogementIndisponibleError(ErreurMetier):
    """La chambre, son studio ou son bâtiment n'est pas en BON_ETAT."""
class CapaciteDepasseeError(ErreurMetier):
    """La chambre a déjà autant d'occupants que sa capacité."""
class PaiementInsuffisantError(ErreurMetier):
    """Moins de mois payés que le minimum (3 à l'entrée, 1 ensuite)."""
class ResidentDejaLogeError(ErreurMetier):
    """Le résident a déjà une affectation active."""
class DonneeInvalideError(ErreurMetier):
    """Valeur interdite (capacité 5, sexe inconnu, cause absente...)."""
