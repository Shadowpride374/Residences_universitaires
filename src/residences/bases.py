"""Stockage SQLite."""

import sqlite3

from residences.config import NOM_BASE
from residences.database import creer_tables, get_connexion
from residences.init_db import generer_structure
from residences.models.logement import Resident
from residences.stockage import Stockage


class StockageSQLite(Stockage):
    """Stockage dans un fichier SQLite."""

    def __init__(self, chemin: str = NOM_BASE) -> None:
        """Ouvre la base située au chemin donné."""
        self._connexion = get_connexion(chemin)

    @property
    def connexion(self) -> sqlite3.Connection:
        """Connexion utilisée par les services."""
        return self._connexion

    def est_initialise(self) -> bool:
        """Indique si les tables existent."""
        ligne = self._connexion.execute(
            "SELECT 1 FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "Batiment"),
        ).fetchone()
        return ligne is not None

    def initialiser(self) -> None:
        """Crée les tables et les bâtiments de départ."""
        creer_tables(self._connexion)
        generer_structure(self._connexion)

    def lister_residents(self, statut: str | None = None) -> list[Resident]:
        """Renvoie les résidents, éventuellement filtrés par statut."""
        lignes = self._connexion.execute(
            "SELECT * FROM Resident WHERE ? IS NULL OR statut = ? ORDER BY nom, prenom",
            (statut, statut),
        )
        return [Resident.from_row(ligne) for ligne in lignes]

    def rechercher_residents(self, texte: str) -> list[Resident]:
        """Cherche dans le matricule, le nom et le prénom."""
        motif = f"%{texte.strip()}%"
        lignes = self._connexion.execute(
            "SELECT * FROM Resident WHERE matricule LIKE ? OR nom LIKE ? "
            "OR prenom LIKE ? ORDER BY nom, prenom",
            (motif, motif, motif),
        )
        return [Resident.from_row(ligne) for ligne in lignes]

    def enregistrer_resident(self, resident: Resident) -> None:
        """Enregistre les modifications d'un résident existant."""
        with self._connexion:
            self._connexion.execute(
                "UPDATE Resident SET nom = ?, prenom = ?, filiere = ?, niveau = ?, "
                "telephone = ? WHERE id = ?",
                (
                    resident.nom,
                    resident.prenom,
                    resident.filiere,
                    resident.niveau,
                    resident.telephone,
                    resident.id,
                ),
            )

    def fermer(self) -> None:
        """Ferme la connexion."""
        self._connexion.close()
