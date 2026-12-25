"""Classes du logement."""

import sqlite3
from dataclasses import dataclass

from residences.config import CAPACITES_VALIDES
from residences.enums import Etat, Genre, StatutResident
from residences.erreurs import DonneeInvalideError
from residences.models.controles import exiger_choix, exiger_positif, exiger_texte


@dataclass
class Batiment:
    """Bâtiment réservé à un genre."""

    id: int
    nom: str
    genre: str
    etat: str

    def __post_init__(self) -> None:
        """Refuse les valeurs incohérentes."""
        exiger_texte(self.nom, "nom")
        exiger_choix(self.genre, Genre, "genre")
        exiger_choix(self.etat, Etat, "état")

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Batiment:
        """Construit l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Studio:
    """Studio d'un bâtiment."""

    id: int
    batiment_id: int
    numero: int
    etat: str

    def __post_init__(self) -> None:
        """Refuse les valeurs incohérentes."""
        exiger_positif(self.numero, "numéro")
        exiger_choix(self.etat, Etat, "état")

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Studio:
        """Construit l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Chambre:
    """Chambre de 3 ou 4 places."""

    id: int
    studio_id: int
    numero: int
    capacite: int
    etat: str

    def __post_init__(self) -> None:
        """Refuse les valeurs incohérentes."""
        exiger_positif(self.numero, "numéro")
        if self.capacite not in CAPACITES_VALIDES:
            raise DonneeInvalideError("La capacité doit être 3 ou 4")
        exiger_choix(self.etat, Etat, "état")

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Chambre:
        """Construit l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Resident:
    """Étudiant ou étudiante hébergé."""

    id: int
    matricule: str
    nom: str
    prenom: str
    sexe: str
    filiere: str
    niveau: str
    telephone: str
    statut: str
    date_naissance: str | None = None
    lieu_naissance: str | None = None
    nationalite: str | None = None
    annee_universitaire: str | None = None
    date_inscription: str | None = None
    photo: str | None = None

    def __post_init__(self) -> None:
        """Refuse les valeurs incohérentes."""
        for champ in ("matricule", "nom", "prenom", "filiere", "niveau", "telephone"):
            exiger_texte(getattr(self, champ), champ)
        if self.sexe not in ("M", "F"):
            raise DonneeInvalideError("Le sexe doit être M ou F")
        exiger_choix(self.statut, StatutResident, "statut")

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Resident:
        """Construit l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Affectation:
    """Séjour d'un résident dans une chambre."""

    id: int
    resident_id: int
    chambre_id: int
    date_entree: str
    date_sortie: str | None
    date_sortie_prevue: str | None
    motif_fin: str | None
    affectation_suivante_id: int | None

    def __post_init__(self) -> None:
        """Refuse les valeurs incohérentes."""
        for sortie in (self.date_sortie, self.date_sortie_prevue):
            if sortie is not None and sortie < self.date_entree:
                raise DonneeInvalideError("La sortie précède la date d'entrée")

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Affectation:
        """Construit l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))


@dataclass
class Paiement:
    """Paiement de loyer."""

    id: int
    affectation_id: int
    date_paiement: str
    nb_mois: int
    montant: int

    def __post_init__(self) -> None:
        """Refuse les valeurs incohérentes."""
        exiger_positif(self.nb_mois, "nombre de mois")
        exiger_positif(self.montant, "montant")

    @classmethod
    def from_row(cls, ligne: sqlite3.Row) -> Paiement:
        """Construit l'objet à partir d'une ligne SQL."""
        return cls(**dict(ligne))
