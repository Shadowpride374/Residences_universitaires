"""Réglages de l'application."""

from pathlib import Path

# --- Fichiers et dossiers ---
NOM_BASE = "residences.db"
FICHIER_SCHEMA = Path(__file__).with_name("schema.sql")
DOSSIER_RAPPORTS = "rapports"
FORMAT_DATE = "%Y-%m-%d"

# --- Paiements (en francs CFA) ---
PRIX_MENSUEL = 10_000
MOIS_MIN_PREMIER_PAIEMENT = 3
MOIS_MIN_PAIEMENT_SUIVANT = 1

# --- Structure physique ---
CHAMBRES_PAR_STUDIO = 2
CAPACITES_VALIDES = (3, 4)
STUDIOS_PAR_BATIMENT = 30
BATIMENTS_DEMO = [  # (nom, genre) : à ajuster si 10 bâtiments
    ("A", "GARCONS"),
    ("B", "GARCONS"),
    ("C", "GARCONS"),
    ("D", "FILLES"),
    ("E", "FILLES"),
]

# --- Délais (en jours) ---
JOURS_ALERTE_SORTIE = 15
JOURS_ALERTE_PAIEMENT = 15
JOURS_ENTRE_INSPECTIONS = 30
