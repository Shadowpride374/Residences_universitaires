# Tâche automatique de chaque semaine :
#  - places libres par bâtiment ;
#  - affectations qui se terminent dans les 15 jours ;
#  - paiements, interventions, éléments hors service, inspections à faire.

import os
import time
from datetime import timedelta

from residences.config import DOSSIER_RAPPORTS, JOURS_ALERTE_SORTIE
from residences.database import get_connexion
from residences.dates import aujourdhui, en_date, en_texte
from residences.repositories.entretien_repo import lister_interventions_ouvertes
from residences.repositories.logement_repo import (
    lister_affectations_finissant,
    lister_elements_hors_service,
)
from residences.services.entretien import interventions_en_retard
from residences.services.graphique import generer_graphique
from residences.services.inspection import chambres_a_inspecter
from residences.services.paiement import (
    lister_impayes,
    lister_paiements_bientot_expires,
)
from residences.services.statistiques import stats_par_batiment


def collecter_donnees_rapport(conn, date_ref):
    """Renvoie un dictionnaire avec toutes les informations du rapport."""
    limite = en_texte(en_date(date_ref) + timedelta(days=JOURS_ALERTE_SORTIE))
    return {
        "places_par_batiment": stats_par_batiment(conn),
        "sorties_proches": lister_affectations_finissant(conn, date_ref, limite),
        "paiements_bientot_expires": lister_paiements_bientot_expires(conn, date_ref),
        "impayes": lister_impayes(conn, date_ref),
        "interventions_ouvertes": lister_interventions_ouvertes(conn),
        "interventions_en_retard": interventions_en_retard(conn, date_ref),
        "hors_service": lister_elements_hors_service(conn),
        "chambres_a_inspecter": chambres_a_inspecter(conn, date_ref),
    }


def generer_rapport_texte(donnees, date_ref):
    """Transforme le dictionnaire en texte lisible,
    regroupé par genre puis par bâtiment."""
    lignes = []
    lignes.append("RAPPORT HEBDOMADAIRE - " + date_ref)
    lignes.append("=" * 50)
    lignes.append("")

    lignes.append("1. PLACES PAR BÂTIMENT")
    for genre in ("GARCONS", "FILLES"):
        lignes.append("  " + genre)
        for bat in donnees["places_par_batiment"]:
            if bat["genre"] != genre:
                continue
            s = bat["situation"]
            lignes.append(
                "    Bâtiment "
                + bat["nom"]
                + " : "
                + str(s["libres"])
                + " libres, "
                + str(s["occupees"])
                + " occupées, "
                + str(s["maintenance"])
                + " en maintenance, "
                + str(s["hors_service"])
                + " hors service (taux "
                + str(bat["taux"])
                + " %)"
            )
    lignes.append("")

    lignes.append(
        "2. AFFECTATIONS QUI SE TERMINENT DANS " + str(JOURS_ALERTE_SORTIE) + " JOURS"
    )
    if len(donnees["sorties_proches"]) == 0:
        lignes.append("    Aucune")
    for sortie in donnees["sorties_proches"]:
        lignes.append(
            "    "
            + sortie["nom"]
            + " "
            + sortie["prenom"]
            + " : sortie prévue le "
            + sortie["date_sortie_prevue"]
        )
    lignes.append("")

    lignes.append("3. PAIEMENTS QUI EXPIRENT BIENTÔT")
    if len(donnees["paiements_bientot_expires"]) == 0:
        lignes.append("    Aucun")
    for resident, fin in donnees["paiements_bientot_expires"]:
        lignes.append(
            "    " + resident.nom + " " + resident.prenom + " : payé jusqu'au " + fin
        )
    lignes.append("")

    lignes.append("4. IMPAYÉS")
    if len(donnees["impayes"]) == 0:
        lignes.append("    Aucun")
    for resident, retard in donnees["impayes"]:
        lignes.append(
            "    "
            + resident.nom
            + " "
            + resident.prenom
            + " : "
            + str(retard)
            + " jours de retard"
        )
    lignes.append("")

    lignes.append("5. INTERVENTIONS")
    lignes.append("    Ouvertes : " + str(len(donnees["interventions_ouvertes"])))
    lignes.append("    En retard : " + str(len(donnees["interventions_en_retard"])))
    for interv in donnees["interventions_en_retard"]:
        lignes.append(
            "      - n°"
            + str(interv.id)
            + " (fin prévue "
            + interv.date_fin_prevue
            + ") "
            + str(interv.description)
        )
    lignes.append("")

    lignes.append("6. ÉLÉMENTS HORS SERVICE")
    if len(donnees["hors_service"]) == 0:
        lignes.append("    Aucun")
    for element in donnees["hors_service"]:
        lignes.append("    " + element)
    lignes.append("")

    lignes.append("7. CHAMBRES À INSPECTER (jamais inspectées ou trop anciennes)")
    lignes.append("    Nombre : " + str(len(donnees["chambres_a_inspecter"])))
    return "\n".join(lignes)


def sauvegarder_rapport(texte, date_ref):
    """Écrit rapports/rapport_AAAA-MM-JJ.txt. Renvoie le chemin."""
    os.makedirs(DOSSIER_RAPPORTS, exist_ok=True)
    chemin = os.path.join(DOSSIER_RAPPORTS, "rapport_" + date_ref + ".txt")
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(texte)
    return chemin


def lancer_rapport_hebdo():
    """Ouvre la base, collecte, écrit le rapport, fait le graphique."""
    date_ref = en_texte(aujourdhui())
    conn = get_connexion()
    try:
        donnees = collecter_donnees_rapport(conn, date_ref)
        texte = generer_rapport_texte(donnees, date_ref)
        chemin = sauvegarder_rapport(texte, date_ref)
        chemin_image = generer_graphique(conn)
        print("Rapport écrit :", chemin)
        print("Graphique écrit :", chemin_image)
    finally:
        conn.close()


def planifier_rapport_hebdo(heure="08:00"):
    """Lance le rapport chaque lundi à l'heure donnée (bibliothèque schedule).
    Ce programme doit rester ouvert. Autre solution : le planificateur
    de tâches Windows ou cron."""
    import schedule  # importé ici : pas besoin pour les tests

    schedule.every().monday.at(heure).do(lancer_rapport_hebdo)
    print("Rapport planifié chaque lundi à", heure, "(Ctrl+C pour arrêter)")
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    lancer_rapport_hebdo()
