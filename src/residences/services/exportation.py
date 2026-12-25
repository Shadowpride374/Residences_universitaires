"""Exportation des données en CSV et en JSON."""

import csv
import json
import sqlite3
from pathlib import Path

from residences.dates import aujourdhui, en_texte
from residences.models.logement import Resident
from residences.services.statistiques import tableau_occupation

COLONNES = (
    "matricule",
    "nom",
    "prenom",
    "sexe",
    "filiere",
    "niveau",
    "telephone",
    "statut",
)


def exporter_residents_csv(residents: list[Resident], chemin: str) -> int:
    """Écrit la liste des résidents et renvoie leur nombre."""
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(COLONNES)
        for resident in residents:
            ecrivain.writerow([getattr(resident, colonne) for colonne in COLONNES])
    return len(residents)


def exporter_bilan_json(conn: sqlite3.Connection, chemin: str) -> None:
    """Écrit le bilan d'occupation par bâtiment."""
    bilan = {
        "date": en_texte(aujourdhui()),
        "batiments": tableau_occupation(conn).to_dict(orient="records"),
    }
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(bilan, fichier, ensure_ascii=False, indent=2)
