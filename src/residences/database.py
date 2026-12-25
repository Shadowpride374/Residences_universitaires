"""Connexion à la base SQLite."""

# ouverture de la base et création des tables.
import sqlite3

from residences.config import FICHIER_SCHEMA, NOM_BASE


def get_connexion(chemin: str = NOM_BASE) -> sqlite3.Connection:
    """Ouvre la base SQLite et renvoie la connexion."""
    conn = sqlite3.connect(chemin)
    # Avec row_factory, on lit les colonnes par leur nom : ligne["nom"]
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def creer_tables(conn: sqlite3.Connection) -> None:
    """Lit schema.sql et crée toutes les tables."""
    with open(FICHIER_SCHEMA, encoding="utf-8") as fichier:
        texte = fichier.read()
    conn.executescript(texte)
    conn.commit()
