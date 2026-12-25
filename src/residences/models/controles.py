"""Contrôles partagés par les classes du domaine."""

from enum import StrEnum

from residences.erreurs import DonneeInvalideError


def exiger_texte(valeur: str, nom: str) -> None:
    """Refuse un texte vide."""
    if not str(valeur).strip():
        raise DonneeInvalideError(f"Champ obligatoire : {nom}")


def exiger_positif(valeur: int, nom: str) -> None:
    """Refuse un nombre nul ou négatif."""
    if valeur < 1:
        raise DonneeInvalideError(f"Valeur strictement positive attendue : {nom}")


def exiger_choix(valeur: str, choix: type[StrEnum], nom: str) -> None:
    """Refuse une valeur absente de l'énumération."""
    if valeur not in [element.value for element in choix]:
        raise DonneeInvalideError(f"Valeur inconnue pour {nom} : {valeur}")
