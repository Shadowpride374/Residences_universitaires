from dataclasses import dataclass
from typing import Optional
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
    date_naissance: Optional[str] = None
    lieu_naissance: Optional[str] = None
    nationalite: Optional[str] = None
    annee_universitaire: Optional[str] = None
    date_inscription : Optional[str] = None
    photo: Optional[str] = None

    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))
    
@dataclass
class Affectation:
    id: int
    resident_id: int
    chambre_id: int
    date_entree: str
    date_sortie: Optional[str]
    date_sortie_prevue: Optional[str]
    motif_fin: Optional[str]
    affectation_suivante_id: Optional[int]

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
