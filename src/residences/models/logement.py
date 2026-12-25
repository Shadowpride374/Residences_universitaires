from dataclasses import dataclass


@dataclass
class Batiment:
    id: int
    nom: str
    genre: str
    etat: str

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))


@dataclass
class Studio:
    id: int
    batiment_id: int
    numero: int
    etat: str

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))


@dataclass
class Chambre:
    id: int
    studio_id: int
    numero: int
    capacite: int
    etat: str

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))


@dataclass
class Resident:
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

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))


@dataclass
class Affectation:
    id: int
    resident_id: int
    chambre_id: int
    date_entree: str
    date_sortie: str | None
    date_sortie_prevue: str | None
    motif_fin: str | None
    affectation_suivante_id: int | None

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))


@dataclass
class Paiement:
    id: int
    affectation_id: int
    date_paiement: str
    nb_mois: int
    montant: int

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))
