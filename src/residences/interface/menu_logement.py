"""Menu logement et argent."""

# residences/interface/menu_logement.py
import sqlite3

from residences.dates import aujourdhui, en_texte
from residences.enums import genre_pour_sexe
from residences.erreurs import ErreurMetier, exiger_trouve
from residences.interface.saisie import (
    choisir_dans_liste,
    saisir_date,
    saisir_entier,
    saisir_texte,
)
from residences.repositories.logement_repo import (
    chercher_resident_par_matricule,
    compter_occupants,
    lire_affectation_active,
    lire_studio,
    lister_batiments,
    lister_chambres_batiment,
    lister_tous_les_residents,
)
from residences.services.affectation import (
    chambres_disponibles,
    inscrire_et_affecter,
    terminer_sejour,
)
from residences.services.exportation import exporter_residents_csv
from residences.services.importation import importer_residents
from residences.services.paiement import date_paye_jusqu_au, enregistrer_paiement
from residences.services.statistiques import resume_par_genre, stats_par_batiment


def afficher_menu_logement(conn: sqlite3.Connection) -> None:
    """Boucle du menu logement."""
    while True:
        print()
        print("=== LOGEMENT ET ARGENT ===")
        print("1) Inscrire un résident et l'affecter à une chambre")
        print("2) Enregistrer un paiement")
        print("3) Fin de séjour d'un résident")
        print("4) Statistiques d'occupation")
        print("5) Importer des résidents (CSV)")
        print("0) Retour")
        choix = saisir_entier("Votre choix", 0, 5)
        if choix == 0:
            return
        elif choix == 1:
            ecran_inscrire_et_affecter(conn)
        elif choix == 2:
            ecran_paiement(conn)
        elif choix == 3:
            ecran_fin_sejour(conn)
        elif choix == 4:
            ecran_statistiques(conn)
        elif choix == 5:
            ecran_importation(conn)


def ecran_inscrire_et_affecter(conn: sqlite3.Connection) -> None:
    """Inscrit un résident et lui donne une chambre."""
    print("--- Nouvelle inscription ---")
    donnees = {}
    donnees["matricule"] = saisir_texte("Matricule")
    donnees["nom"] = saisir_texte("Nom")
    donnees["prenom"] = saisir_texte("Prénom")

    position = choisir_dans_liste("Sexe", ["Masculin", "Féminin"])
    if position == 0:
        donnees["sexe"] = "M"
    else:
        donnees["sexe"] = "F"

    donnees["filiere"] = saisir_texte("Filière")
    donnees["niveau"] = saisir_texte("Niveau (L1, L2, L3, M1, M2)")
    donnees["telephone"] = saisir_texte("Téléphone")

    # On propose seulement les bâtiments du bon genre.
    genre = genre_pour_sexe(donnees["sexe"])
    batiments = []
    for batiment in lister_batiments(conn):
        if batiment.genre == genre:
            batiments.append(batiment)
    if len(batiments) == 0:
        print("Aucun bâtiment pour ce genre.")
        return
    noms = []
    for batiment in batiments:
        noms.append("Bâtiment " + batiment.nom)
    position = choisir_dans_liste("Choisissez le bâtiment", noms)
    batiment = batiments[position]

    # Chambres libres de ce bâtiment
    libres = chambres_disponibles(conn, genre)
    chambres = []
    textes = []
    for chambre in lister_chambres_batiment(conn, batiment.id):
        if chambre.id in libres:
            studio = exiger_trouve(lire_studio(conn, chambre.studio_id))
            places = chambre.capacite - compter_occupants(conn, chambre.id)
            chambres.append(chambre)
            textes.append(
                "Studio "
                + str(studio.numero)
                + " - chambre "
                + str(chambre.numero)
                + " ("
                + str(places)
                + " place(s) libre(s))"
            )
    if len(chambres) == 0:
        print("Aucune chambre libre dans ce bâtiment.")
        return
    position = choisir_dans_liste("Choisissez la chambre", textes)
    chambre = chambres[position]

    nb_mois = saisir_entier("Nombre de mois payés (minimum 3)", 1)
    date_entree = saisir_date("Date d'entrée", en_texte(aujourdhui()))

    try:
        with conn:
            affectation_id = inscrire_et_affecter(
                conn, donnees, chambre.id, date_entree, nb_mois
            )
        print("Inscription réussie (affectation n°" + str(affectation_id) + ").")
        print("Payé jusqu'au :", date_paye_jusqu_au(conn, affectation_id))
    except ErreurMetier as erreur:
        print("REFUSÉ :", erreur)
        return

    # La liste est réécrite après chaque inscription.
    try:
        exporter_residents_csv(
            lister_tous_les_residents(conn), "rapports/residents.csv"
        )
        print("Liste mise à jour : rapports/residents.csv")
    except OSError as erreur:
        print("Liste non mise à jour :", erreur)


def ecran_paiement(conn: sqlite3.Connection) -> None:
    """Enregistre un paiement."""
    print("--- Paiement ---")
    matricule = saisir_texte("Matricule du résident")
    resident = chercher_resident_par_matricule(conn, matricule)
    if resident is None:
        print("Résident introuvable.")
        return
    affectation = lire_affectation_active(conn, resident.id)
    if affectation is None:
        print("Ce résident n'a pas de chambre active.")
        return
    nb_mois = saisir_entier("Nombre de mois à payer", 1)
    date_paiement = saisir_date("Date du paiement", en_texte(aujourdhui()))
    try:
        with conn:
            enregistrer_paiement(conn, affectation.id, nb_mois, date_paiement)
        print(
            "Paiement enregistré. Payé jusqu'au :",
            date_paye_jusqu_au(conn, affectation.id),
        )
    except ErreurMetier as erreur:
        print("REFUSÉ :", erreur)


def ecran_fin_sejour(conn: sqlite3.Connection) -> None:
    """Termine un séjour."""
    print("--- Fin de séjour ---")
    matricule = saisir_texte("Matricule du résident")
    resident = chercher_resident_par_matricule(conn, matricule)
    if resident is None:
        print("Résident introuvable.")
        return
    date_sortie = saisir_date("Date de sortie", en_texte(aujourdhui()))
    try:
        with conn:
            terminer_sejour(conn, resident.id, date_sortie)
        print("Séjour terminé.")
    except ErreurMetier as erreur:
        print("REFUSÉ :", erreur)


def ecran_statistiques(conn: sqlite3.Connection) -> None:
    """Affiche les statistiques."""
    print("--- Statistiques d'occupation ---")
    for bat in stats_par_batiment(conn):
        s = bat["situation"]
        print(
            "Bâtiment",
            bat["nom"],
            "(" + bat["genre"] + ") :",
            s["occupees"],
            "occupées /",
            s["total"],
            "places -",
            s["libres"],
            "libres - taux",
            bat["taux"],
            "%",
        )
    print()
    print("Résumé par genre :")
    print(resume_par_genre(conn).to_string())


def ecran_importation(conn: sqlite3.Connection) -> None:
    """Importe un fichier CSV."""
    print("--- Importation CSV ---")
    chemin = saisir_texte("Chemin du fichier (ex. donnees/residents.csv)")
    try:
        importes, rejets = importer_residents(conn, chemin)
    except (OSError, UnicodeDecodeError) as erreur:
        print("Impossible de lire le fichier :", erreur)
        return
    print(importes, "résident(s) importé(s).")
    for numero, message in rejets:
        print("  Ligne", numero, "rejetée :", message)
