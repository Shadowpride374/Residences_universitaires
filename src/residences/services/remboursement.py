"""Calcul des remboursements."""

import sqlite3
from datetime import timedelta

from residences.config import PRIX_MENSUEL
from residences.dates import en_date, fin_de_couverture
from residences.repositories.entretien_repo import creer_remboursement
from residences.repositories.logement_repo import total_mois_payes
from residences.services.paiement import date_debut_sejour


def mois_restants(
    conn: sqlite3.Connection, affectation_id: int, date_depart: str
) -> int:
    """Calcul des mois restant à rembourser, seul les mois entiers doivent être rembourser"""
    total = total_mois_payes(conn, affectation_id)
    if total == 0:
        return 0

    debut = en_date(date_debut_sejour(conn, affectation_id))
    depart = en_date(date_depart)

    nombre = 0
    for numero_periode in range(total):
        fin_precedente = fin_de_couverture(debut, numero_periode)
        debut_periode = fin_precedente + timedelta(days=1)
        if debut_periode > depart:
            nombre = nombre + 1
    return nombre


def calculer_remboursement(
    conn: sqlite3.Connection, affectation_id: int, date_depart: str
) -> int:
    """mois restants x prix d'un mois."""
    a_rembourser = mois_restants(conn, affectation_id, date_depart) * PRIX_MENSUEL
    return a_rembourser


def rembourser(
    conn: sqlite3.Connection, affectation_id: int, date: str, motif: str
) -> int:
    """Calcule, enregistre un Remboursement (si le montant est > 0)
    et renvoie le montant (0 s'il n'y a rien à rembourser)."""
    montant = calculer_remboursement(conn, affectation_id, date)
    if montant > 0:
        creer_remboursement(conn, affectation_id, montant, date, motif)
    return montant
