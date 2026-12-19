
"""Regles d'argent : nombre de mois, couverture, impayes.

Les fonctions ne font pas de SQL : on leur donne des donnees deja lues.
Les dates sont toujours du texte "AAAA-MM-JJ".
"""

from datetime import date

from residences.dates import en_date, en_texte, fin_de_couverture
from residences.erreurs import ErreurMetier

# A deplacer dans config.py si tu veux
MOIS_MIN_PREMIER_PAIEMENT = 3
MOIS_MIN_SUIVANT = 1


def verifier_nb_mois(nb_mois, premier_paiement):
    """Leve une erreur si le nombre de mois est trop petit."""
    if premier_paiement:
        minimum = MOIS_MIN_PREMIER_PAIEMENT
    else:
        minimum = MOIS_MIN_SUIVANT
    if nb_mois < minimum:
        raise ErreurMetier(
            f"Minimum {minimum} mois pour ce paiement (recu : {nb_mois})."
        )


def calculer_montant(nb_mois, prix_mensuel):
    """Montant total = mois x prix mensuel."""
    return nb_mois * prix_mensuel


def total_mois_payes(paiements):
    """Additionne les mois de tous les paiements (toute la chaine de sejour)."""
    total = 0
    for paiement in paiements:
        total = total + paiement.nb_mois
    return total


def date_paye_jusqu_au(date_entree, paiements):
    """Dernier jour couvert par les paiements (texte AAAA-MM-JJ)."""
    total = total_mois_payes(paiements)
    # fin_de_couverture travaille avec des objets date, pas du texte
    fin = fin_de_couverture(en_date(date_entree), total)
    return en_texte(fin)


def jours_de_retard(paye_jusqu_au, aujourdhui):
    """Nombre de jours de retard (0 si le resident est a jour)."""
    fin = date.fromisoformat(paye_jusqu_au)
    jour = date.fromisoformat(aujourdhui)
    retard = (jour - fin).days
    if retard < 0:
        return 0
    return retard


def lister_impayes(residents, aujourdhui):
    """residents : liste de (nom, date_entree, paiements).

    Retourne la liste des (nom, jours_de_retard) pour ceux en retard.
    """
    impayes = []
    for nom, date_entree, paiements in residents:
        paye_jusqu_au = date_paye_jusqu_au(date_entree, paiements)
        retard = jours_de_retard(paye_jusqu_au, aujourdhui)
        if retard > 0:
            impayes.append((nom, retard))
    return impayes