"""Tests des statistiques."""

from types import SimpleNamespace

from residences.enums import Etat
from residences.services import statistiques


def preparer(monkeypatch, chambres):
    """chambres : liste de (capacite, occupants, etat). Remplace la base."""
    liste = []
    occupants = {}
    etats = {}
    for numero, (capacite, nb_occupants, etat) in enumerate(chambres, start=1):
        liste.append(SimpleNamespace(id=numero, capacite=capacite))
        occupants[numero] = nb_occupants
        etats[numero] = etat

    faux_repo = SimpleNamespace(
        lister_toutes_les_chambres=lambda conn: liste,
        compter_occupants=lambda conn, chambre_id: occupants[chambre_id],
    )
    monkeypatch.setattr(statistiques, "logement_repo", faux_repo)
    monkeypatch.setattr(
        statistiques, "etat_effectif_chambre", lambda conn, chambre_id: etats[chambre_id]
    )


def test_places_libres(monkeypatch):
    preparer(monkeypatch, [(3, 0, Etat.BON_ETAT), (4, 1, Etat.BON_ETAT)])
    situation = statistiques.places_par_situation(None)
    assert situation["libres"] == 6


def test_places_occupees(monkeypatch):
    preparer(monkeypatch, [(3, 2, Etat.BON_ETAT), (4, 1, Etat.BON_ETAT)])
    situation = statistiques.places_par_situation(None)
    assert situation["occupees"] == 3


def test_chambre_en_maintenance_compte_dans_maintenance(monkeypatch):
    preparer(monkeypatch, [(3, 1, Etat.EN_MAINTENANCE)])
    situation = statistiques.places_par_situation(None)
    assert situation["maintenance"] == 3
    assert situation["libres"] == 0
    assert situation["occupees"] == 0


def test_chambre_hors_service(monkeypatch):
    preparer(monkeypatch, [(4, 0, Etat.HORS_SERVICE)])
    situation = statistiques.places_par_situation(None)
    assert situation["hors_service"] == 4


def test_la_somme_des_categories_donne_le_total(monkeypatch):
    preparer(monkeypatch, [
        (3, 2, Etat.BON_ETAT),
        (4, 0, Etat.EN_MAINTENANCE),
        (3, 0, Etat.HORS_SERVICE),
        (4, 4, Etat.BON_ETAT),
    ])
    situation = statistiques.places_par_situation(None)
    assert sum(situation.values()) == 14


def test_taux_occupation(monkeypatch):
    preparer(monkeypatch, [(4, 2, Etat.BON_ETAT), (4, 0, Etat.BON_ETAT)])
    assert statistiques.taux_occupation(None) == 25.0
    preparer(monkeypatch, [])
    assert statistiques.taux_occupation(None) == 0.0
