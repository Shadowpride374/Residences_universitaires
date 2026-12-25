"""Classes de l'entretien."""

import sqlite3
from dataclasses import dataclass


@dataclass
class Inspection:
    """Inspection d'un logement."""

    id: int
    batiment_id: int | None
    studio_id: int | None
    chambre_id: int | None
    type: str
    date_inspection: str
    inspecteur: str
    decision: str
    cause: str | None  # None si la décision est GARDER_OUVERTE
    observations: str | None

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Inspection:
        """Crée l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Intervention:
    """Travaux sur un logement."""

    id: int
    batiment_id: int | None
    studio_id: int | None
    chambre_id: int | None
    type: str
    description: str | None
    date_debut: str
    date_fin_prevue: str | None
    date_fin_reelle: str | None
    statut: str

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Intervention:
        """Crée l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Renvoi:
    """Renvoi d'un résident."""

    id: int
    resident_id: int
    affectation_id: int
    inspection_id: int | None  # None si le renvoi n'est pas lié à une inspection
    date_renvoi: str
    cause: str
    description: str | None
    decide_par: str
    origine: str

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Renvoi:
        """Crée l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Remboursement:
    """Argent rendu à un résident."""

    id: int
    affectation_id: int
    montant: int
    date_remboursement: str
    motif: str

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Remboursement:
        """Crée l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))
