
from dataclasses import dataclass
from typing import Optional

@dataclass
class Inspection:
    id: int
    batiment_id: Optional[int]
    studio_id: Optional[int]
    chambre_id: Optional[int]
    type: str
    date_inspection: str
    inspecteur: str
    decision: str
    cause: Optional[str]          # None si la décision est GARDER_OUVERTE
    observations: Optional[str]

    @classmethod
    def from_row(cls,ligne):
        return cls(**dict(ligne))


@dataclass
class Intervention:
    id: int
    batiment_id: Optional[int]
    studio_id: Optional[int]
    chambre_id: Optional[int]
    type: str
    description: Optional[str]
    date_debut: str
    date_fin_prevue: Optional[str]
    date_fin_reelle: Optional[str]
    statut: str
   
    @classmethod
    def from_row(cls, ligne):
        return cls(**dict(ligne))

@dataclass
class Renvoi:
    id: int
    resident_id: int
    affectation_id: int
    inspection_id: Optional[int]  # None si le renvoi n'est pas lié à une inspection
    date_renvoi: str
    cause: str
    description: Optional[str]
    decide_par: str
    origine: str

    @classmethod
    def from_row(cls,ligne) : 
        return cls(**dict(ligne))


@dataclass 
class Remboursement : 
    id: int
    affectation_id: int
    montant: int
    date_remboursement: str
    motif: str
    @classmethod 
    def from_row(cls,ligne) : 
        return cls(**dict(ligne))
        
