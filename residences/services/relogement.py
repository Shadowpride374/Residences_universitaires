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


def trouver_chambre_relogement(conn, resident_id, chambres_exclues):
    """Cherche une chambre libre du même genre. Renvoie un id si une chambre libre est trouvé ou None sinon"""
    resident = lire_resident(conn, resident_id)
    genre = genre_pour_sexe(resident.sexe)
    libres = chambres_disponibles(conn, genre, chambres_exclues)
    if len(libres) == 0:
        return None
    return libres[0]


def reloger_resident(conn, resident_id, date, chambres_exclues):
    """2 affectations actives pour un même resident est impossible,  donc on
    finit la ^remière avant la 2e, si aucun relogement n'est possible, la fonction retourne  REMBOURSE sinon RELOGE"""
     ancienne = lire_affectation_active(conn, resident_id)
    nouvelle_chambre = trouver_chambre_relogement(
        conn, resident_id, chambres_exclues)

    if nouvelle_chambre is not None:
        #  on termine l'ancienne
        terminer_affectation(conn, ancienne.id, date, MotifFin.RELOGEMENT)
        # on crée la nouvelle (SANS nouveau paiement)
        date_prevue = ancienne.date_sortie_prevue
        if date_prevue is not None and date_prevue < date:
            date_prevue = None
        nouvelle_id = creer_affectation(
            conn, resident_id, nouvelle_chambre, date, date_prevue)
        #  on relie l'ancienne à la nouvelle
        lier_affectation_suivante(conn, ancienne.id, nouvelle_id)
        return "RELOGE"

    # Aucune chambre libre ON ET  fin à l'affectation et on rembourse
    terminer_affectation(
        conn, ancienne.id, date, MotifFin.FERMETURE_SANS_SOLUTION)
    rembourser(conn, ancienne.id, date, "Fermeture sans solution de relogement")
    modifier_statut_resident(conn, resident_id, StatutResident.ANCIEN)
    return "REMBOURSE"

    def traiter_fermeture(conn, type_cible, cible_id, date):
    """Pour chaque résident concerné, on appelle reloger_resident.
    La fonction renvoie une liste de (resident_id, "RELOGE" ou "REMBOURSE")."""
    exclues = chambres_de_cible(conn, type_cible, cible_id)
    residents = residents_concernes(conn, type_cible, cible_id)

    bilan = []
    for resident_id in residents:
        resultat = reloger_resident(conn, resident_id, date, exclues)
        bilan.append((resident_id, resultat))
    return bilan

    



