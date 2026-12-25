from datetime import timedelta

from residences.config import (
    JOURS_ALERTE_PAIEMENT,
    MOIS_MIN_PAIEMENT_SUIVANT,
    MOIS_MIN_PREMIER_PAIEMENT,
    PRIX_MENSUEL,
)
from residences.dates import en_date, en_texte, fin_de_couverture, jours_entre
from residences.erreurs import DonneeInvalideError, PaiementInsuffisantError
from residences.repositories.entretien_repo import somme_remboursements
from residences.repositories.logement_repo import (
    creer_paiement,
    lire_affectation,
    lire_resident,
    lister_affectations_actives,
    lister_chaine_sejour,
    somme_paiements,
    total_mois_payes,
)


def calculer_montant(nb_mois):
    """nb_mois x prix d'un mois."""
    if nb_mois < 1:
        raise DonneeInvalideError("Il faut payer au moins 1 mois")
    return nb_mois * PRIX_MENSUEL


def verifier_nb_mois(nb_mois, premier_paiement):
    """Lève PaiementInsuffisantError si le nombre de mois est trop petit."""
    if premier_paiement:
        minimum = MOIS_MIN_PREMIER_PAIEMENT
    else:
        minimum = MOIS_MIN_PAIEMENT_SUIVANT
    if nb_mois > 120:
        raise DonneeInvalideError("Maximum 120 mois par paiement")
    if nb_mois < minimum:
        raise PaiementInsuffisantError(
            "Minimum " + str(minimum) + " mois (vous avez demandé " + str(nb_mois) + ")"
        )


def enregistrer_paiement(conn, affectation_id, nb_mois, date_paiement):
    """Vérifie, calcule le montant et enregistre. Renvoie l'id du paiement.
    Le paiement est un « premier paiement » si le séjour n'a encore
    aucun mois payé (on regarde toute la chaîne de relogements)."""
    deja_paye = total_mois_payes(conn, affectation_id)
    premier = deja_paye == 0
    verifier_nb_mois(nb_mois, premier)
    montant = calculer_montant(nb_mois)
    return creer_paiement(conn, affectation_id, date_paiement, nb_mois, montant)


def date_debut_sejour(conn, affectation_id):
    """Date d'entrée de la PREMIÈRE affectation de la chaîne (texte)."""
    chaine = lister_chaine_sejour(conn, affectation_id)
    premiere = lire_affectation(conn, chaine[0])
    return premiere.date_entree


def date_paye_jusqu_au(conn, affectation_id):
    """Dernier jour couvert par les paiements (texte), ou None si rien payé."""
    total = total_mois_payes(conn, affectation_id)
    if total == 0:
        return None
    debut = en_date(date_debut_sejour(conn, affectation_id))
    fin = fin_de_couverture(debut, total)
    return en_texte(fin)


def est_a_jour(conn, affectation_id, date_ref):
    """True si la couverture va jusqu'à date_ref (ou plus loin)."""
    paye_jusqu_au = date_paye_jusqu_au(conn, affectation_id)
    if paye_jusqu_au is None:
        return False
    return paye_jusqu_au >= date_ref


def lister_impayes(conn, date_ref):
    """Liste de (resident, jours de retard) pour les affectations actives
    dont la couverture est dépassée."""
    resultat = []
    for affectation in lister_affectations_actives(conn):
        paye_jusqu_au = date_paye_jusqu_au(conn, affectation.id)
        if paye_jusqu_au is None:
            paye_jusqu_au = affectation.date_entree
        if paye_jusqu_au < date_ref:
            retard = jours_entre(en_date(paye_jusqu_au), en_date(date_ref))
            resident = lire_resident(conn, affectation.resident_id)
            resultat.append((resident, retard))
    return resultat


def lister_paiements_bientot_expires(conn, date_ref, jours=JOURS_ALERTE_PAIEMENT):
    """Affectations actives dont la couverture finit dans les prochains jours.
    Renvoie une liste de (resident, date de fin de couverture)."""
    limite = en_texte(en_date(date_ref) + timedelta(days=jours))
    resultat = []
    for affectation in lister_affectations_actives(conn):
        paye_jusqu_au = date_paye_jusqu_au(conn, affectation.id)
        if paye_jusqu_au is None:
            continue
        if paye_jusqu_au >= date_ref and paye_jusqu_au <= limite:
            resident = lire_resident(conn, affectation.resident_id)
            resultat.append((resident, paye_jusqu_au))
    return resultat


def total_encaisse(conn, date_debut=None, date_fin=None):
    """Somme des paiements dans la période, moins les remboursements."""
    paye = somme_paiements(conn, date_debut, date_fin)
    rembourse = somme_remboursements(conn, date_debut, date_fin)
    return paye - rembourse
