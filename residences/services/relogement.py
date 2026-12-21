"""Pour changer de chabre aux résidents"""

from residences.enums import MotifFin, StatutResident, genre_pour_sexe
from residences.repositories.logement_repo import (
    lire_resident, lire_affectation_active, terminer_affectation,
    creer_affectation, lier_affectation_suivante,
    lister_affectations_actives_chambre, modifier_statut_resident)
from residences.services.etat import chambres_de_cible
from residences.services.affectation import chambres_disponibles
from residences.services.remboursement import rembourser


def residents_concernes(conn, type_cible, cible_id):
    """La liste des résidents qui ont une affectation active dans la cible."""
    ids = []
    for chambre_id in chambres_de_cible(conn, type_cible, cible_id):
        for affectation in lister_affectations_actives_chambre(conn, chambre_id):
            ids.append(affectation.resident_id)
    return ids


