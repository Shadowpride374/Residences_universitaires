# residences/dates.py : petites fonctions de dates utilisées partout.
# Les dates sont stockées en texte ISO ("2026-12-01") et manipulées
# en objets datetime.date.
import calendar
from datetime import date, timedelta


def en_date(texte):
    """Convertit "2026-12-01" en objet date."""
    return date.fromisoformat(texte)


def en_texte(d):
    """Convertit une date en texte ISO ("2026-12-01")."""
    return d.isoformat()


def aujourdhui():
    """Date du jour (une seule fonction : pratique pour les tests)."""
    return date.today()


def fin_de_couverture(date_debut, nb_mois):
    """Avance de nb_mois mois, puis retire 1 jour.

    2026-10-01 + 3 mois -> 2026-12-31
    2026-10-15 + 3 mois -> 2027-01-14
    Gère les mois courts : si le jour n'existe pas dans le mois d'arrivée
    (ex. 31 janvier + 1 mois), on prend le dernier jour de ce mois.
    """
    total = date_debut.month - 1 + nb_mois
    annee = date_debut.year + total // 12
    mois = total % 12 + 1
    dernier_jour = calendar.monthrange(annee, mois)[1]
    jour = min(date_debut.day, dernier_jour)
    return date(annee, mois, jour) - timedelta(days=1)


def jours_entre(d1, d2):
    """Nombre de jours entre deux dates (d2 - d1)."""
    return (d2 - d1).days
