"""Graphique d'occupation."""

import os
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from residences.config import DOSSIER_RAPPORTS
from residences.repositories.logement_repo import lister_batiments
from residences.services.statistiques import places_par_situation


def donnees_graphique(conn: sqlite3.Connection) -> dict[str, dict[str, int]]:
    """Renvoie un dictionnaire {étiquette du bâtiment: situation en places}."""
    donnees = {}
    for batiment in lister_batiments(conn):
        etiquette = batiment.nom + " (" + batiment.genre + ")"
        donnees[etiquette] = places_par_situation(conn, batiment_id=batiment.id)
    return donnees


def dessiner_graphique_occupation(
    donnees: dict[str, dict[str, int]], chemin_image: str
) -> None:
    """Dessine les barres empilées et enregistre l'image PNG."""
    noms = list(donnees.keys())
    occupees = []
    libres = []
    maintenance = []
    hors_service = []
    for nom in noms:
        situation = donnees[nom]
        occupees.append(situation["occupees"])
        libres.append(situation["libres"])
        maintenance.append(situation["maintenance"])
        hors_service.append(situation["hors_service"])

    figure, axe = plt.subplots(figsize=(9, 5))

    axe.bar(noms, occupees, label="Occupées", color="#d9534f")
    fond = occupees[:]
    axe.bar(noms, libres, bottom=fond, label="Libres", color="#5cb85c")
    fond = [fond[i] + libres[i] for i in range(len(noms))]
    axe.bar(noms, maintenance, bottom=fond, label="En maintenance", color="#f0ad4e")
    fond = [fond[i] + maintenance[i] for i in range(len(noms))]
    axe.bar(noms, hors_service, bottom=fond, label="Hors service", color="#777777")

    axe.set_title("Occupation des places par bâtiment")
    axe.set_ylabel("Nombre de places")
    axe.legend(loc="upper left", bbox_to_anchor=(1.01, 1))  # légende à droite
    figure.tight_layout()
    figure.savefig(chemin_image)
    plt.close(figure)


def generer_graphique(conn: sqlite3.Connection, chemin_image: str | None = None) -> str:
    """Enchaîne les deux fonctions. Renvoie le chemin de l'image."""
    if chemin_image is None:
        os.makedirs(DOSSIER_RAPPORTS, exist_ok=True)
        chemin_image = os.path.join(DOSSIER_RAPPORTS, "occupation.png")
    donnees = donnees_graphique(conn)
    dessiner_graphique_occupation(donnees, chemin_image)
    return chemin_image
