"""Tâche automatique hebdomadaire : places libres et sorties proches."""

import argparse
import logging
import os
import sqlite3
from datetime import timedelta
from typing import Any

from residences.config import DOSSIER_RAPPORTS, JOURS_ALERTE_SORTIE, NOM_BASE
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

logger = logging.getLogger(__name__)


def collecter_donnees_rapport(
    conn: sqlite3.Connection, date_ref: str
) -> dict[str, Any]:
    """Renvoie toutes les informations du rapport."""
    limite = en_texte(en_date(date_ref) + timedelta(days=JOURS_ALERTE_SORTIE))
    return {
        "places": stats_par_batiment(conn),
        "sorties_proches": lister_affectations_finissant(conn, date_ref, limite),
        "expirations": lister_paiements_bientot_expires(conn, date_ref),
        "impayes": lister_impayes(conn, date_ref),
        "ouvertes": lister_interventions_ouvertes(conn),
        "retards": interventions_en_retard(conn, date_ref),
        "hors_service": lister_elements_hors_service(conn),
        "a_inspecter": chambres_a_inspecter(conn, date_ref),
    }


def generer_rapport_texte(donnees: dict[str, Any], date_ref: str) -> str:
    """Transforme les données en texte lisible."""
    lignes = ["RAPPORT HEBDOMADAIRE - " + date_ref, "=" * 50, ""]

    lignes.append("1. PLACES PAR BÂTIMENT")
    for bat in sorted(donnees["places"], key=lambda b: b["genre"]):
        s = bat["situation"]
        lignes.append(f"    Bâtiment {bat['nom']} ({bat['genre']})")
        lignes.append(f"      libres : {s['libres']}")
        lignes.append(f"      occupées : {s['occupees']}")
        lignes.append(f"      en maintenance : {s['maintenance']}")
        lignes.append(f"      hors service : {s['hors_service']}")
        lignes.append(f"      taux : {bat['taux']} %")

    lignes.append("")
    lignes.append("2. SORTIES PRÉVUES BIENTÔT")
    for sortie in donnees["sorties_proches"]:
        nom = sortie["nom"] + " " + sortie["prenom"]
        lignes.append(f"    {nom} : {sortie['date_sortie_prevue']}")

    lignes.append("")
    lignes.append("3. PAIEMENTS QUI EXPIRENT BIENTÔT")
    for resident, fin in donnees["expirations"]:
        nom = resident.nom + " " + resident.prenom
        lignes.append(f"    {nom} : payé jusqu'au {fin}")

    lignes.append("")
    lignes.append("4. IMPAYÉS")
    for resident, retard in donnees["impayes"]:
        nom = resident.nom + " " + resident.prenom
        lignes.append(f"    {nom} : {retard} jours de retard")

    lignes.append("")
    lignes.append("5. INTERVENTIONS")
    lignes.append(f"    Ouvertes : {len(donnees['ouvertes'])}")
    lignes.append(f"    En retard : {len(donnees['retards'])}")

    lignes.append("")
    lignes.append("6. ÉLÉMENTS HORS SERVICE")
    for element in donnees["hors_service"]:
        lignes.append("    " + element)

    lignes.append("")
    lignes.append("7. CHAMBRES À INSPECTER")
    lignes.append(f"    Nombre : {len(donnees['a_inspecter'])}")
    return "\n".join(lignes)


def sauvegarder_rapport(
    texte: str, date_ref: str, dossier: str = DOSSIER_RAPPORTS
) -> str:
    """Écrit le rapport daté et renvoie son chemin."""
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, "rapport_" + date_ref + ".txt")
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(texte)
    return chemin


def main(arguments: list[str] | None = None) -> int:
    """Génère le rapport ; renvoie 0 (succès) ou 1 (échec)."""
    analyseur = argparse.ArgumentParser(description="Rapport des résidences.")
    analyseur.add_argument("--base", default=NOM_BASE)
    analyseur.add_argument("--dossier", default=DOSSIER_RAPPORTS)
    options = analyseur.parse_args(arguments)
    logging.basicConfig(level=logging.INFO)
    if not os.path.isfile(options.base):
        logger.error("Base introuvable : %s", options.base)
        return 1
    date_ref = en_texte(aujourdhui())
    try:
        conn = get_connexion(options.base)
        try:
            donnees = collecter_donnees_rapport(conn, date_ref)
            texte = generer_rapport_texte(donnees, date_ref)
            chemin = sauvegarder_rapport(texte, date_ref, options.dossier)
            image = os.path.join(options.dossier, "occupation.png")
            generer_graphique(conn, image)
        finally:
            conn.close()
    except (sqlite3.Error, OSError):
        logger.exception("Échec de la génération du rapport")
        return 1
    logger.info("Rapport écrit : %s", chemin)
    logger.info("Graphique écrit : %s", image)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
