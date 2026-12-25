"""Requêtes SQL de l'entretien."""

import sqlite3

from residences.enums import TypeCible
from residences.erreurs import exiger_trouve
from residences.models.entretien import Inspection, Intervention, Remboursement, Renvoi


def _colonnes_cible(
    type_cible: TypeCible, cible_id: int
) -> tuple[int | None, int | None, int | None]:
    """recupération des colonnes ciblées par les actions d'entretien"""
    if type_cible == TypeCible.BATIMENT:
        return (cible_id, None, None)
    if type_cible == TypeCible.STUDIO:
        return (None, cible_id, None)
    if type_cible == TypeCible.CHAMBRE:
        return (None, None, cible_id)
    raise ValueError("Type de cible inconnu : " + str(type_cible))


def _nom_colonne_cible(type_cible: TypeCible) -> str:
    """recuperation des noms des colonnes ciblées"""
    if type_cible == TypeCible.BATIMENT:
        return "batiment_id"
    if type_cible == TypeCible.STUDIO:
        return "studio_id"
    if type_cible == TypeCible.CHAMBRE:
        return "chambre_id"
    raise ValueError("Type de cible inconnu : " + str(type_cible))


def cible_de_intervention(intervention: Intervention) -> tuple[TypeCible, int]:
    """Renvoie (type_cible, cible_id) d'une Intervention."""
    if intervention.batiment_id is not None:
        return (TypeCible.BATIMENT, intervention.batiment_id)
    if intervention.studio_id is not None:
        return (TypeCible.STUDIO, intervention.studio_id)
    return (TypeCible.CHAMBRE, exiger_trouve(intervention.chambre_id))


# -----------------------------------------------------#
# Intervention
# -------------------------------------------------------#


def creer_intervention(
    conn: sqlite3.Connection,
    type_cible: TypeCible,
    cible_id: int,
    type_intervention: str,
    description: str | None,
    date_debut: str,
    date_fin_prevue: str | None = None,
) -> int:
    """Insert une intervention ouverte dans la base"""
    bat, stu, cha = _colonnes_cible(type_cible, cible_id)
    curseur = conn.execute(
        "INSERT INTO Intervention (batiment_id, studio_id, chambre_id, type, "
        "description, date_debut, date_fin_prevue) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (bat, stu, cha, type_intervention, description, date_debut, date_fin_prevue),
    )
    return exiger_trouve(curseur.lastrowid)


def lire_intervention(
    conn: sqlite3.Connection, intervention_id: int
) -> Intervention | None:
    """Cherche une intervention par son id."""
    ligne = conn.execute(
        "SELECT * FROM Intervention WHERE id = ?", (intervention_id,)
    ).fetchone()
    if ligne is None:
        return None
    return Intervention.from_row(ligne)


def terminer_intervention(
    conn: sqlite3.Connection, intervention_id: int, date_fin_reelle: str
) -> None:
    """mettre fin à une intervention en mettant le statut à TERMINEE"""
    conn.execute(
        "UPDATE Intervention SET statut = 'TERMINEE', date_fin_reelle = ? WHERE id = ?",
        (date_fin_reelle, intervention_id),
    )


def lister_interventions_ouvertes(
    conn: sqlite3.Connection,
    type_cible: TypeCible | None = None,
    cible_id: int | None = None,
) -> list[Intervention]:
    """Toutes les interventions ouvertes, ou celles d'une seule cible."""
    if type_cible is None:
        lignes = conn.execute(
            "SELECT * FROM Intervention WHERE statut = 'OUVERTE' ORDER BY id"
        ).fetchall()
    else:
        colonne = _nom_colonne_cible(type_cible)
        lignes = conn.execute(
            "SELECT * FROM Intervention WHERE statut = 'OUVERTE' AND "
            + colonne
            + " = ? ORDER BY id",
            (cible_id,),
        ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Intervention.from_row(ligne))
    return resultat


def lister_interventions_en_retard(
    conn: sqlite3.Connection, date_ref: str
) -> list[Intervention]:
    """Interventions ouvertes dont la fin prévue est avant date_ref."""
    lignes = conn.execute(
        "SELECT * FROM Intervention WHERE statut = 'OUVERTE' "
        "AND date_fin_prevue IS NOT NULL AND date_fin_prevue < ? ORDER BY id",
        (date_ref,),
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Intervention.from_row(ligne))
    return resultat


# ---------------------------------------------------------------
# INSPECTIONS
# ---------------------------------------------------------------


def creer_inspection(
    conn: sqlite3.Connection,
    type_cible: TypeCible,
    cible_id: int,
    type_inspection: str,
    date_inspection: str,
    inspecteur: str,
    decision: str,
    cause: str | None,
    observations: str | None,
) -> int:
    """Insère l'inspection et renvoie son id."""
    bat, stu, cha = _colonnes_cible(type_cible, cible_id)
    curseur = conn.execute(
        "INSERT INTO Inspection (batiment_id, studio_id, chambre_id, type, "
        "date_inspection, inspecteur, decision, cause, observations) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            bat,
            stu,
            cha,
            type_inspection,
            date_inspection,
            inspecteur,
            decision,
            cause,
            observations,
        ),
    )
    return exiger_trouve(curseur.lastrowid)


def lier_residents_inspection(
    conn: sqlite3.Connection, inspection_id: int, liste_resident_ids: list[int]
) -> None:
    """Remplit la table inspection_resident."""
    for resident_id in liste_resident_ids:
        conn.execute(
            "INSERT INTO Inspection_resident (inspection_id, resident_id) "
            "VALUES (?, ?)",
            (inspection_id, resident_id),
        )


def lire_inspection(conn: sqlite3.Connection, inspection_id: int) -> Inspection | None:
    """Cherche une inspection par son id."""
    ligne = conn.execute(
        "SELECT * FROM Inspection WHERE id = ?", (inspection_id,)
    ).fetchone()
    if ligne is None:
        return None
    return Inspection.from_row(ligne)


def derniere_inspection(
    conn: sqlite3.Connection, type_cible: TypeCible, cible_id: int
) -> Inspection | None:
    """L'inspection la plus récente de la cible, ou None."""
    colonne = _nom_colonne_cible(type_cible)
    ligne = conn.execute(
        "SELECT * FROM Inspection WHERE " + colonne + " = ? "
        "ORDER BY date_inspection DESC, id DESC LIMIT 1",
        (cible_id,),
    ).fetchone()
    if ligne is None:
        return None
    return Inspection.from_row(ligne)


# ----------------------------------------------
# Renvoi
# ----------------------------------------------------


def creer_renvoi(
    conn: sqlite3.Connection,
    resident_id: int,
    affectation_id: int,
    date_renvoi: str,
    cause: str,
    description: str | None,
    decide_par: str,
    origine: str,
    inspection_id: int | None = None,
) -> int:
    """Enregistre un renvoi."""
    curseur = conn.execute(
        "INSERT INTO Renvoi (resident_id, affectation_id, inspection_id, "
        "date_renvoi, cause, description, decide_par, origine) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            resident_id,
            affectation_id,
            inspection_id,
            date_renvoi,
            cause,
            description,
            decide_par,
            origine,
        ),
    )
    return exiger_trouve(curseur.lastrowid)


def lister_renvois_resident(conn: sqlite3.Connection, resident_id: int) -> list[Renvoi]:
    """Liste les renvois d'un résident."""
    lignes = conn.execute(
        "SELECT * FROM Renvoi WHERE resident_id = ? ORDER BY id", (resident_id,)
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Renvoi.from_row(ligne))
    return resultat


# On ne peut pas annuler un renvoi ou le modifier

# ------------------------------------------------------------------------------------
# REMBOURSEMENTS
# Remboursement en cas de départ avant la date ou de manque de place pour relogement
# -----------------------------------------------------------------------------------


def creer_remboursement(
    conn: sqlite3.Connection,
    affectation_id: int,
    montant: int,
    date_remboursement: str,
    motif: str,
) -> int:
    """Enregistre un remboursement."""
    curseur = conn.execute(
        "INSERT INTO Remboursement (affectation_id, montant, "
        "date_remboursement, motif) VALUES (?, ?, ?, ?)",
        (affectation_id, montant, date_remboursement, motif),
    )
    return exiger_trouve(curseur.lastrowid)


def lister_remboursements(
    conn: sqlite3.Connection, affectation_id: int
) -> list[Remboursement]:
    """Liste les remboursements d'un séjour."""
    lignes = conn.execute(
        "SELECT * FROM Remboursement WHERE affectation_id = ? ORDER BY id",
        (affectation_id,),
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Remboursement.from_row(ligne))
    return resultat


def somme_remboursements(
    conn: sqlite3.Connection, date_debut: str | None = None, date_fin: str | None = None
) -> int:
    """Somme des remboursements (entre deux dates facultatives)."""
    requete = "SELECT COALESCE(SUM(montant), 0) FROM Remboursement WHERE 1 = 1"
    valeurs = []
    if date_debut is not None:
        requete = requete + " AND date_remboursement >= ?"
        valeurs.append(date_debut)
    if date_fin is not None:
        requete = requete + " AND date_remboursement <= ?"
        valeurs.append(date_fin)
    return conn.execute(requete, valeurs).fetchone()[0]
