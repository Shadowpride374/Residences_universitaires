from residences.enums import TypeCible
from residences.models.entretien import (
    Intervention, Inspection, Renvoi, Remboursement)

 
 def _colonnes_cible(type_cible, cible_id):


    """ recupération des colonnes ciblées par les actions d'entretien"""
       if type_cible == TypeCible.BATIMENT:
        return (cible_id, None, None)
    if type_cible == TypeCible.STUDIO:
        return (None, cible_id, None)
    if type_cible == TypeCible.CHAMBRE:
        return (None, None, cible_id)
    raise ValueError("Type de cible inconnu : " + str(type_cible))


def _nom_colonne_cible(type_cible):

    """recuperation des noms des colonnes ciblées"""
     if type_cible == TypeCible.BATIMENT:
        return "batiment_id"
    if type_cible == TypeCible.STUDIO:
        return "studio_id"
    if type_cible == TypeCible.CHAMBRE:
        return "chambre_id"
    raise ValueError("Type de cible inconnu : " + str(type_cible))



def cible_de_intervention(intervention):
    """Renvoie (type_cible, cible_id) d'une Intervention."""
    if intervention.batiment_id is not None:
        return (TypeCible.BATIMENT, intervention.batiment_id)
    if intervention.studio_id is not None:
        return (TypeCible.STUDIO, intervention.studio_id)
    return (TypeCible.CHAMBRE, intervention.chambre_id)


     



      