from residences.enums import Etat, TypeCible
from residences.repositories.logement_repo import (
    lire_batiment,
    lire_chambre,
    lire_studio,
    lister_chambres_batiment,
    lister_chambres_studio,
    modifier_etat_batiment,
    modifier_etat_chambre,
    modifier_etat_studio,
)


def etat_propre(conn, type_cible, cible_id):
    """L'état stocké sur la cible elle-même"""
    if type_cible == TypeCible.BATIMENT:
        return lire_batiment(conn, cible_id).etat
    if type_cible == TypeCible.STUDIO:
        return lire_studio(conn, cible_id).etat
    if type_cible == TypeCible.CHAMBRE:
        return lire_chambre(conn, cible_id).etat
    raise ValueError("Type de cible inconnu : " + str(type_cible))


def etat_effectif_chambre(conn, chambre_id):
    """Le pire des trois états : chambre, son studio, son bâtiment."""
    chambre = lire_chambre(conn, chambre_id)
    studio = lire_studio(conn, chambre.studio_id)
    batiment = lire_batiment(conn, studio.batiment_id)
    les_trois = [chambre.etat, studio.etat, batiment.etat]

    if Etat.HORS_SERVICE in les_trois:
        return Etat.HORS_SERVICE
    if Etat.EN_MAINTENANCE in les_trois:
        return Etat.EN_MAINTENANCE
    return Etat.BON_ETAT


def chambre_est_utilisable(conn, chambre_id):
    """True seulement si l'état effectif est BON_ETAT."""
    return etat_effectif_chambre(conn, chambre_id) == Etat.BON_ETAT


def chambres_de_cible(conn, type_cible, cible_id):
    """Liste des ids de chambres concernées par la cible :
    une chambre, les 2 d'un studio, ou toutes celles d'un bâtiment."""
    if type_cible == TypeCible.CHAMBRE:
        return [cible_id]
    ids = []
    if type_cible == TypeCible.STUDIO:
        for chambre in lister_chambres_studio(conn, cible_id):
            ids.append(chambre.id)
    elif type_cible == TypeCible.BATIMENT:
        for chambre in lister_chambres_batiment(conn, cible_id):
            ids.append(chambre.id)
    return ids


def changer_etat(conn, type_cible, cible_id, nouvel_etat):
    """Change l'état de la cible (appelle le bon modifier_etat_*)."""
    if type_cible == TypeCible.BATIMENT:
        modifier_etat_batiment(conn, cible_id, nouvel_etat)
    elif type_cible == TypeCible.STUDIO:
        modifier_etat_studio(conn, cible_id, nouvel_etat)
    elif type_cible == TypeCible.CHAMBRE:
        modifier_etat_chambre(conn, cible_id, nouvel_etat)
    else:
        raise ValueError("Type de cible inconnu : " + str(type_cible))
