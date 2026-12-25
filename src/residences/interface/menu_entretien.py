"""Menu entretien et sanctions."""

import sqlite3
from typing import Any

from residences.dates import aujourdhui, en_texte
from residences.enums import (
    CauseInspection,
    CauseRenvoi,
    Decision,
    TypeCible,
    TypeInspection,
)
from residences.erreurs import ErreurMetier, exiger_trouve
from residences.interface.saisie import (
    choisir_dans_liste,
    saisir_date,
    saisir_entier,
    saisir_texte,
)
from residences.repositories.entretien_repo import lister_interventions_ouvertes
from residences.repositories.logement_repo import (
    chercher_resident_par_matricule,
    chercher_studio_par_numero,
    lire_resident,
    lister_batiments,
    lister_chambres_studio,
)
from residences.services.entretien import cloturer_intervention, ouvrir_intervention
from residences.services.graphique import generer_graphique
from residences.services.inspection import enregistrer_inspection
from residences.services.relogement import residents_concernes
from residences.services.renvoi import renvoyer_resident
from residences.taches.rapport_hebdo import (
    collecter_donnees_rapport,
    generer_rapport_texte,
    sauvegarder_rapport,
)


def afficher_menu_entretien(conn: sqlite3.Connection) -> None:
    """Boucle du menu entretien et sanctions."""
    while True:
        print()
        print("=== ENTRETIEN ET SANCTIONS ===")
        print("1) Enregistrer une inspection")
        print("2) Ouvrir une intervention")
        print("3) Clôturer une intervention")
        print("4) Renvoyer un résident")
        print("5) Générer le rapport et le graphique maintenant")
        print("0) Retour")
        choix = saisir_entier("Votre choix", 0, 5)
        if choix == 0:
            return
        elif choix == 1:
            ecran_inspection(conn)
        elif choix == 2:
            ecran_intervention(conn)
        elif choix == 3:
            ecran_cloture_intervention(conn)
        elif choix == 4:
            ecran_renvoi(conn)
        elif choix == 5:
            try:
                ecran_rapport(conn)
            except OSError as erreur:
                print("Écriture impossible :", erreur)


def choisir_cible(conn: sqlite3.Connection) -> tuple[TypeCible, int]:
    """On demande : bâtiment, studio ou chambre , puis on envoie (type_cible, cible_id)."""
    position = choisir_dans_liste(
        "Quelle cible ?", ["Un bâtiment", "Un studio", "Une chambre"]
    )

    if position == 0:
        batiments = lister_batiments(conn)
        noms = []
        for batiment in batiments:
            noms.append("Bâtiment " + batiment.nom + " (" + batiment.genre + ")")
        choix = choisir_dans_liste("Quel bâtiment ?", noms)
        return (TypeCible.BATIMENT, batiments[choix].id)

    while True:
        numero = saisir_entier("Numéro du studio", 1)
        studio = chercher_studio_par_numero(conn, numero)
        if studio is not None:
            break
        print("  -> Ce studio n'existe pas.")

    if position == 1:
        return (TypeCible.STUDIO, studio.id)

    chambres = lister_chambres_studio(conn, studio.id)
    noms = []
    for chambre in chambres:
        noms.append(
            "Chambre " + str(chambre.numero) + " (" + str(chambre.capacite) + " places)"
        )
    choix = choisir_dans_liste("Quelle chambre ?", noms)
    return (TypeCible.CHAMBRE, chambres[choix].id)


def ecran_inspection(conn: sqlite3.Connection) -> None:
    """Saisit une inspection."""
    print("--- Inspection ---")
    type_cible, cible_id = choisir_cible(conn)

    types = [
        TypeInspection.ROUTINE,
        TypeInspection.ENTREE_SORTIE,
        TypeInspection.SECURITE,
        TypeInspection.SUIVI,
    ]
    position = choisir_dans_liste("Type d'inspection", [t.value for t in types])
    type_inspection = types[position]

    inspecteur = saisir_texte("Nom de l'inspecteur")
    date = saisir_date("Date de l'inspection", en_texte(aujourdhui()))

    decisions = [
        Decision.GARDER_OUVERTE,
        Decision.METTRE_EN_MAINTENANCE,
        Decision.FERMER,
    ]
    position = choisir_dans_liste("Décision", [d.value for d in decisions])
    decision = decisions[position]

    cause = None
    residents_choisis = None
    cause_renvoi = None

    if decision != Decision.GARDER_OUVERTE:
        causes = [CauseInspection.RESIDENTS, CauseInspection.INFRASTRUCTURE]
        position = choisir_dans_liste("Cause", [c.value for c in causes])
        cause = causes[position]

        if cause == CauseInspection.RESIDENTS:
            residents_choisis = choisir_residents(conn, type_cible, cible_id)
            if len(residents_choisis) == 0:
                print("Aucun résident désigné : inspection annulée.")
                return
            liste = [c.value for c in CauseRenvoi]
            position = choisir_dans_liste("Cause du renvoi", liste)
            cause_renvoi = list(CauseRenvoi)[position]

    observations = saisir_texte("Observations", obligatoire=False)

    try:
        with conn:
            bilan = enregistrer_inspection(
                conn,
                type_cible,
                cible_id,
                type_inspection,
                date,
                inspecteur,
                decision,
                cause,
                residents_choisis,
                observations,
                cause_renvoi,
            )
        afficher_bilan(bilan)
    except ErreurMetier as erreur:
        print("REFUSÉ :", erreur)


def choisir_residents(
    conn: sqlite3.Connection, type_cible: TypeCible, cible_id: int
) -> list[int]:
    """Liste les résidents de la cible et laisse choisir lesquels sont
    visés (tous par défaut). Renvoie une liste d'ids."""
    ids = residents_concernes(conn, type_cible, cible_id)
    if len(ids) == 0:
        print("Aucun résident dans cette cible.")
        return []
    print("Résidents présents :")
    for resident_id in ids:
        resident = exiger_trouve(lire_resident(conn, resident_id))
        print("  -", resident.matricule, resident.nom, resident.prenom)
    reponse = saisir_texte("Tous sont concernés ? (o/n)").lower()
    if reponse == "o":
        return ids

    choisis = []
    for resident_id in ids:
        resident = exiger_trouve(lire_resident(conn, resident_id))
        question = "Désigner " + resident.nom + " " + resident.prenom + " ? (o/n)"
        if saisir_texte(question).lower() == "o":
            choisis.append(resident_id)
    return choisis


def afficher_bilan(bilan: dict[str, Any]) -> None:
    """Affiche le résultat d'une inspection."""
    print("Inspection enregistrée (n°" + str(bilan["inspection_id"]) + ").")
    for resident_id, renvoi_id in bilan["renvoyes"]:
        print("  Résident", resident_id, "renvoyé (renvoi n°" + str(renvoi_id) + ")")
    for resident_id, resultat in bilan["relogements"]:
        if resultat == "RELOGE":
            print("  Résident", resident_id, ": relogé")
        else:
            print("  Résident", resident_id, ": aucune chambre libre, remboursé")


def ecran_intervention(conn: sqlite3.Connection) -> None:
    """Ouvre une intervention."""
    print("--- Nouvelle intervention ---")
    type_cible, cible_id = choisir_cible(conn)
    type_intervention = saisir_texte("Type (plomberie, électricité, peinture...)")
    description = saisir_texte("Description", obligatoire=False)
    date_debut = saisir_date("Date de début", en_texte(aujourdhui()))
    fin_prevue: str | None = saisir_texte(
        "Fin prévue AAAA-MM-JJ (facultatif)", obligatoire=False
    )
    if fin_prevue == "":
        fin_prevue = None
    try:
        with conn:
            interv_id = ouvrir_intervention(
                conn,
                type_cible,
                cible_id,
                type_intervention,
                description,
                date_debut,
                fin_prevue,
            )
        print("Intervention n°" + str(interv_id) + " ouverte.")
    except ErreurMetier as erreur:
        print("REFUSÉ :", erreur)


def ecran_cloture_intervention(conn: sqlite3.Connection) -> None:
    """Clôture une intervention."""
    print("--- Clôturer une intervention ---")
    ouvertes = lister_interventions_ouvertes(conn)
    if len(ouvertes) == 0:
        print("Aucune intervention ouverte.")
        return
    textes = []
    for interv in ouvertes:
        textes.append(
            "n°"
            + str(interv.id)
            + " "
            + interv.type
            + " (début "
            + interv.date_debut
            + ")"
        )
    position = choisir_dans_liste("Quelle intervention ?", textes)
    date_fin = saisir_date("Date de fin réelle", en_texte(aujourdhui()))
    try:
        with conn:
            cloturer_intervention(conn, ouvertes[position].id, date_fin)
            print("Intervention clôturée.")
    except ErreurMetier as erreur:
        print("Refusé : ", erreur)


def ecran_renvoi(conn: sqlite3.Connection) -> None:
    """Renvoie un résident."""
    print("--- Renvoi d'un résident ---")
    matricule = saisir_texte("Matricule du résident")
    resident = chercher_resident_par_matricule(conn, matricule)
    if resident is None:
        print("Résident introuvable.")
        return
    liste = [c.value for c in CauseRenvoi]
    position = choisir_dans_liste("Cause du renvoi", liste)
    cause = list(CauseRenvoi)[position]
    description = saisir_texte("Description", obligatoire=False)
    decide_par = saisir_texte("Décidé par")
    date = saisir_date("Date du renvoi", en_texte(aujourdhui()))
    try:
        with conn:
            renvoyer_resident(conn, resident.id, cause, description, date, decide_par)
        print("Résident renvoyé. Aucun remboursement.")
    except ErreurMetier as erreur:
        print("REFUSÉ :", erreur)


def ecran_rapport(conn: sqlite3.Connection) -> None:
    """Génère le rapport et le graphique."""
    print("--- Rapport hebdomadaire ---")
    date_ref = en_texte(aujourdhui())
    donnees = collecter_donnees_rapport(conn, date_ref)
    texte = generer_rapport_texte(donnees, date_ref)
    chemin = sauvegarder_rapport(texte, date_ref)
    chemin_image = generer_graphique(conn)
    print(texte)
    print()
    print("Rapport écrit :", chemin)
    print("Graphique écrit :", chemin_image)
