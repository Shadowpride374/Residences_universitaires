"""Règles des inspections."""
# On code les règles des inspections

import sqlite3
from typing import Any

from residences.config import JOURS_ENTRE_INSPECTIONS
from residences.dates import en_date, jours_entre
from residences.enums import CauseInspection, Decision, Etat, TypeCible
from residences.erreurs import DonneeInvalideError, exiger_trouve
from residences.repositories.entretien_repo import (
    creer_inspection,
    derniere_inspection,
    lier_residents_inspection,
)
from residences.repositories.logement_repo import lister_toutes_les_chambres
from residences.services.entretien import ouvrir_intervention
from residences.services.etat import changer_etat
from residences.services.relogement import traiter_fermeture
from residences.services.renvoi import renvoyer_resident


def verifier_decision(
    decision: str, cause: str | None, residents_concernes: list[int] | None
) -> None:
    """ON crontole les données"""
    if decision == Decision.GARDER_OUVERTE:
        if cause is not None:
            raise DonneeInvalideError("On garde ouverte, pas de cause")
        return

    if cause is None:
        raise DonneeInvalideError("La cause est obligatoire")
    # verifierqu'on a au moins un résident concerne par la cause
    if cause == CauseInspection.RESIDENTS and not residents_concernes:
        raise DonneeInvalideError(
            "Cause RESIDENTS : il faut désigner au moins un résident"
        )


def appliquer_decision(
    conn: sqlite3.Connection,
    type_cible: TypeCible,
    cible_id: int,
    decision: str,
    date: str,
    inspecteur: str,
) -> None:
    """GARDER_OUVERTE : rien. METTRE_EN_MAINTENANCE : on ouvre une
    intervention. FERMER : la cible devient HORS_SERVICE."""
    # on retourne rien si la cible,est gardé ouverte
    if decision == Decision.GARDER_OUVERTE:
        return
    # si la décision est de mettre en maintenance on ouvre une intervention
    if decision == Decision.METTRE_EN_MAINTENANCE:
        ouvrir_intervention(
            conn,
            type_cible,
            cible_id,
            "INSPECTION",
            "Maintenance décidée par " + inspecteur,
            date,
        )
        return
        # si la décision est dermer on change l'état à hors service
    if decision == Decision.FERMER:
        changer_etat(conn, type_cible, cible_id, Etat.HORS_SERVICE)


def enregistrer_inspection(
    conn: sqlite3.Connection,
    type_cible: TypeCible,
    cible_id: int,
    type_inspection: str,
    date: str,
    inspecteur: str,
    decision: str,
    cause: str | None = None,
    residents_concernes: list[int] | None = None,
    observations: str | None = "",
    cause_renvoi: str | None = None,
) -> dict[str, Any]:
    """Enregistre une inspection et applique ses conséquences.
    Renvoie dictionnaire comme bilan

    Si cause = RESIDENTS, il faut donner cause_renvoi
    """
    #  on vérifie la décision
    verifier_decision(decision, cause, residents_concernes)
    if cause == CauseInspection.RESIDENTS and cause_renvoi is None:
        raise DonneeInvalideError("Cause RESIDENTS : donnez la cause du renvoi")

    # on crée l'inspection et on lie les résidents
    inspection_id = creer_inspection(
        conn,
        type_cible,
        cible_id,
        type_inspection,
        date,
        inspecteur,
        decision,
        cause,
        observations,
    )
    if residents_concernes is not None:
        lier_residents_inspection(conn, inspection_id, residents_concernes)
    # on creer le bilan
    bilan: dict[str, Any] = {
        "inspection_id": inspection_id,
        "renvoyes": [],
        "relogements": [],
    }

    if cause == CauseInspection.RESIDENTS:
        # on renvoie chaque résident désigné, PUIS on applique la décision
        for resident_id in exiger_trouve(residents_concernes):
            renvoi_id = renvoyer_resident(
                conn,
                resident_id,
                exiger_trouve(cause_renvoi),
                observations,
                date,
                inspecteur,
                inspection_id,
            )
            bilan["renvoyes"].append((resident_id, renvoi_id))
        appliquer_decision(conn, type_cible, cible_id, decision, date, inspecteur)

    elif cause == CauseInspection.INFRASTRUCTURE:
        # on applique la décision D'ABORD (la chambre devient
        #    indisponible), puison reloge les résidents concernés
        appliquer_decision(conn, type_cible, cible_id, decision, date, inspecteur)
        bilan["relogements"] = traiter_fermeture(conn, type_cible, cible_id, date)

    else:
        # GARDER_OUVERTE sans cause
        appliquer_decision(conn, type_cible, cible_id, decision, date, inspecteur)

    return bilan


def chambres_a_inspecter(
    conn: sqlite3.Connection, date_ref: str, jours: int = JOURS_ENTRE_INSPECTIONS
) -> list[int]:
    """ids des chambres jamais inspectées, ou dont la dernière inspection
    date  (on regarde les inspections de la chambre)."""
    resultat = []
    for chambre in lister_toutes_les_chambres(conn):
        derniere = derniere_inspection(conn, TypeCible.CHAMBRE, chambre.id)
        if derniere is None:
            resultat.append(chambre.id)
        else:
            ecart = jours_entre(en_date(derniere.date_inspection), en_date(date_ref))
            if ecart > jours:
                resultat.append(chambre.id)
    return resultat
