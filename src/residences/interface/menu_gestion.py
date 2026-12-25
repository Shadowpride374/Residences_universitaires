"""Menu de consultation, de modification et d'exportation."""

import sqlite3

from residences.dates import aujourdhui, en_texte
from residences.enums import Genre
from residences.erreurs import ErreurMetier, exiger_trouve
from residences.interface.saisie import (
    choisir_dans_liste,
    saisir_date,
    saisir_entier,
    saisir_texte,
)
from residences.models.logement import Batiment, Chambre, Resident
from residences.repositories.logement_repo import (
    chercher_studio_par_numero,
    compter_occupants,
    lire_resident,
    lister_affectations_actives,
    lister_batiments,
    lister_chambres_studio,
    lister_studios_batiment,
)
from residences.services.exportation import (
    exporter_bilan_json,
    exporter_residents_csv,
)
from residences.services.patrimoine import (
    ajouter_batiment,
    ajouter_studio,
    modifier_capacite,
    renommer_batiment,
)
from residences.services.residents import modifier_resident, modifier_sortie_prevue
from residences.stockage import Stockage

CHOIX = [
    "Lister les résidents",
    "Rechercher un résident",
    "Modifier un résident",
    "Lister les affectations en cours",
    "Modifier une date de sortie prévue",
    "Lister les bâtiments",
    "Consulter un studio",
    "Ajouter un bâtiment",
    "Ajouter un studio",
    "Renommer un bâtiment",
    "Modifier la capacité d'une chambre",
    "Exporter (résidents en CSV, bilan en JSON)",
]


def afficher_menu_gestion(stockage: Stockage) -> None:
    """Affiche le menu de gestion en boucle."""
    while True:
        print("\n=== CONSULTATION ET GESTION ===")
        for numero, libelle in enumerate(CHOIX, start=1):
            print(f"{numero}) {libelle}")
        print("0) Retour")
        choix = saisir_entier("Votre choix", 0, len(CHOIX))
        if choix == 0:
            return
        try:
            _executer(stockage, choix)
        except ErreurMetier as erreur:
            print("REFUSÉ :", erreur)
        except OSError as erreur:
            print("Écriture impossible :", erreur)


def _executer(stockage: Stockage, choix: int) -> None:
    """Lance l'écran correspondant au choix."""
    conn = stockage.connexion
    if choix == 1:
        _afficher_residents(stockage.lister_residents())
    elif choix == 2:
        texte = saisir_texte("Matricule, nom ou prénom")
        _afficher_residents(stockage.rechercher_residents(texte))
    elif choix == 3:
        _modifier_resident(stockage)
    elif choix == 4:
        _afficher_affectations(conn)
    elif choix == 5:
        matricule = saisir_texte("Matricule")
        date_prevue = saisir_date("Nouvelle sortie prévue")
        with conn:
            modifier_sortie_prevue(conn, matricule, date_prevue)
        print("Date modifiée.")
    elif choix == 6:
        for b in lister_batiments(conn):
            studios = len(lister_studios_batiment(conn, b.id))
            print(f"{b.nom} ({b.genre}) : {studios} studios, {b.etat}")
    elif choix == 7:
        _consulter_studio(conn)
    elif choix == 8:
        nom = saisir_texte("Nom du bâtiment")
        genres = list(Genre)
        genre = genres[choisir_dans_liste("Genre", [g.value for g in genres])]
        with conn:
            ajouter_batiment(conn, nom, genre)
        print("Bâtiment ajouté.")
    elif choix == 9:
        batiment = _choisir_batiment(conn)
        numero = saisir_entier("Numéro du studio", 1)
        capacites = [
            saisir_entier(f"Capacité de la chambre {i} (3 ou 4)", 3, 4) for i in (1, 2)
        ]
        with conn:
            ajouter_studio(conn, batiment.id, numero, capacites)
        print("Studio ajouté.")
    elif choix == 10:
        batiment = _choisir_batiment(conn)
        nom = saisir_texte("Nouveau nom")
        with conn:
            renommer_batiment(conn, batiment.id, nom)
        print("Bâtiment renommé.")
    elif choix == 11:
        chambre = _choisir_chambre(conn)
        if chambre is not None:
            capacite = saisir_entier("Nouvelle capacité (3 ou 4)", 3, 4)
            with conn:
                modifier_capacite(conn, chambre.id, capacite)
            print("Capacité modifiée.")
    elif choix == 12:
        nombre = exporter_residents_csv(
            stockage.lister_residents(), "rapports/residents.csv"
        )
        exporter_bilan_json(conn, "rapports/bilan.json")
        print(f"{nombre} résident(s) dans rapports/residents.csv")
        print("Bilan écrit dans rapports/bilan.json", en_texte(aujourdhui()))


def _afficher_residents(residents: list[Resident]) -> None:
    """Affiche une liste de résidents."""
    if not residents:
        print("Aucun résident.")
    for r in residents:
        print(
            f"{r.matricule} | {r.nom} {r.prenom} | {r.sexe} | "
            f"{r.filiere} {r.niveau} | {r.telephone} | {r.statut}"
        )


def _modifier_resident(stockage: Stockage) -> None:
    """Saisit les nouvelles valeurs d'un résident."""
    matricule = saisir_texte("Matricule")
    print("Laissez vide pour garder la valeur actuelle.")
    changements = {
        champ: saisir_texte(champ.capitalize(), obligatoire=False)
        for champ in ("nom", "prenom", "filiere", "niveau", "telephone")
    }
    modifier_resident(stockage, matricule, changements)
    print("Résident modifié.")


def _afficher_affectations(conn: sqlite3.Connection) -> None:
    """Affiche les affectations en cours."""
    affectations = lister_affectations_actives(conn)
    if not affectations:
        print("Aucune affectation en cours.")
    for a in affectations:
        resident = exiger_trouve(lire_resident(conn, a.resident_id))
        print(
            f"{resident.matricule} {resident.nom} : entrée {a.date_entree}, "
            f"sortie prévue {a.date_sortie_prevue or '-'}"
        )


def _choisir_batiment(conn: sqlite3.Connection) -> Batiment:
    """Demande de choisir un bâtiment."""
    batiments = lister_batiments(conn)
    noms = [f"{b.nom} ({b.genre})" for b in batiments]
    return batiments[choisir_dans_liste("Quel bâtiment ?", noms)]


def _choisir_chambre(conn: sqlite3.Connection) -> Chambre | None:
    """Demande un studio puis une de ses chambres."""
    studio = chercher_studio_par_numero(conn, saisir_entier("Numéro du studio", 1))
    chambres = [] if studio is None else lister_chambres_studio(conn, studio.id)
    if not chambres:
        print("Aucune chambre pour ce numéro de studio.")
        return None
    noms = [f"Chambre {c.numero} ({c.capacite} places)" for c in chambres]
    return chambres[choisir_dans_liste("Quelle chambre ?", noms)]


def _consulter_studio(conn: sqlite3.Connection) -> None:
    """Affiche les chambres d'un studio et leur occupation."""
    studio = chercher_studio_par_numero(conn, saisir_entier("Numéro du studio", 1))
    if studio is None:
        print("Ce studio n'existe pas.")
        return
    print(f"Studio {studio.numero} : {studio.etat}")
    for c in lister_chambres_studio(conn, studio.id):
        occupants = compter_occupants(conn, c.id)
        print(f"  Chambre {c.numero} : {occupants}/{c.capacite}, {c.etat}")
