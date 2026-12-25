"""Outils pour les dates."""

# residences/dates.py : petites fonctions de dates utilisées partout.
# Les dates sont stockées en texte ISO ("2026-12-01") et manipulées
# en objets datetime.date.
import calendar
from datetime import date, timedelta


def en_date(texte: str) -> date:
    """Convertit "2026-12-01" en objet date."""
    return date.fromisoformat(texte)


def en_texte(d: date) -> str:
    """Convertit une date en texte ISO ("2026-12-01")."""
    return d.isoformat()


def aujourdhui() -> date:
    """Date du jour"""
    return date.today()


def fin_de_couverture(date_debut: date, nb_mois: int) -> date:
    """Avance de nb_mois mois, puis retire 1 jour"""
    total = date_debut.month - 1 + nb_mois
    annee = date_debut.year + total // 12
    mois = total % 12 + 1
    dernier_jour = calendar.monthrange(annee, mois)[1]
    jour = min(date_debut.day, dernier_jour)
    return date(annee, mois, jour) - timedelta(days=1)


def jours_entre(d1: date, d2: date) -> int:
    """Nombre de jours entre deux dates"""
    return (d2 - d1).days
