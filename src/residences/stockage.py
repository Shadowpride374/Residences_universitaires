"""Contrat du stockage de l'application."""

import sqlite3
from abc import ABC, abstractmethod

from residences.models.logement import Resident


class Stockage(ABC):
    """Classe abstraite que tout stockage de l'application doit respecter."""

    @property
    @abstractmethod
    def connexion(self) -> sqlite3.Connection:
        """Connexion utilisée par les services."""

    @abstractmethod
    def est_initialise(self) -> bool:
        """Indique si les tables existent."""

    @abstractmethod
    def initialiser(self) -> None:
        """Crée les tables et les bâtiments de départ."""

    @abstractmethod
    def lister_residents(self, statut: str | None = None) -> list[Resident]:
        """Renvoie les résidents, éventuellement filtrés par statut."""

    @abstractmethod
    def rechercher_residents(self, texte: str) -> list[Resident]:
        """Cherche dans le matricule, le nom et le prénom."""

    @abstractmethod
    def enregistrer_resident(self, resident: Resident) -> None:
        """Enregistre les modifications d'un résident existant."""

    @abstractmethod
    def fermer(self) -> None:
        """Ferme le stockage."""
