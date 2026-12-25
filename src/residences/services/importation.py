"""Importation des résidents depuis un fichier CSV."""

import csv
import sqlite3

from residences.dates import en_date, en_texte
from residences.erreurs import DonneeInvalideError, ErreurMetier
from residences.repositories.logement_repo import (
    chercher_studio_par_numero,
    lister_chambres_studio,
)
from residences.services.affectation import inscrire_et_affecter

CHAMPS_RESIDENT = (
    "matricule",
    "nom",
    "prenom",
    "sexe",
    "filiere",
    "niveau",
    "telephone",
)


def trouver_chambre(conn: sqlite3.Connection, studio: int, chambre: int) -> int:
    """Renvoie l'id de la chambre à partir des numéros de studio et de chambre."""
    trouve = chercher_studio_par_numero(conn, studio)
    if trouve is not None:
        for c in lister_chambres_studio(conn, trouve.id):
            if c.numero == chambre:
                return c.id
    raise DonneeInvalideError(f"Studio {studio}, chambre {chambre} introuvable")


def importer_ligne(conn: sqlite3.Connection, ligne: dict[str, str]) -> None:
    """Inscrit le résident décrit par une ligne du fichier."""
    donnees = {}
    for champ in CHAMPS_RESIDENT:
        valeur = (ligne.get(champ) or "").strip()
        if valeur == "":
            raise DonneeInvalideError(f"Champ vide : {champ}")
        donnees[champ] = valeur
    chambre_id = trouver_chambre(conn, int(ligne["studio"]), int(ligne["chambre"]))
    date_entree = en_texte(en_date(ligne["date_entree"]))
    inscrire_et_affecter(conn, donnees, chambre_id, date_entree, int(ligne["nb_mois"]))


def importer_residents(
    conn: sqlite3.Connection, chemin: str
) -> tuple[int, list[tuple[int, str]]]:
    """Importe le fichier"""
    importes = 0
    rejets = []
    with open(chemin, encoding="utf-8", newline="") as fichier:
        # La ligne 1 est l'en-tête : les données commencent à la ligne 2.
        for numero, ligne in enumerate(csv.DictReader(fichier), start=2):
            try:
                with conn:
                    importer_ligne(conn, ligne)
                importes += 1
            except (
                ErreurMetier,
                ValueError,
                KeyError,
                TypeError,
                OverflowError,
            ) as erreur:
                rejets.append((numero, str(erreur)))
    return importes, rejets
