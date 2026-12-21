
"""Tests des regles d'affectation."""

from types import SimpleNamespace

import pytest

from residences.erreurs import ErreurMetier
from residences.services import affectation

DONNEES = {
    "matricule": "M001", "nom": "Test", "prenom": "Resident", "sexe": "M",
    "filiere": "Informatique", "niveau": "L2", "telephone": "90000000",
}


def preparer(monkeypatch, genre_batiment="GARCONS", capacite=3, occupants=0,
             utilisable=True):
    """Remplace la base par des valeurs simples. Renvoie la liste des ecritures."""
    ecritures = []
    chambre = SimpleNamespace(id=1, capacite=capacite)
    batiment = SimpleNamespace(genre=genre_batiment)

    faux_repo = SimpleNamespace(
        lire_chambre=lambda conn, chambre_id: chambre,
        lire_batiment_de_chambre=lambda conn, chambre_id: batiment,
        compter_occupants=lambda conn, chambre_id: occupants,
        lister_toutes_les_chambres=lambda conn: [chambre],
        creer_resident=lambda conn, **donnees: ecritures.append("resident") or 1,
        creer_affectation=lambda conn, r, c, d: ecritures.append("affectation") or 10,
        creer_paiement=lambda conn, a, d, n, m: ecritures.append("paiement") or 100,
    )
    monkeypatch.setattr(affectation, "logement_repo", faux_repo)
    monkeypatch.setattr(affectation, "chambre_est_utilisable", lambda conn, c: utilisable)
    return ecritures


def test_genre_accepte():
    affectation.verifier_genre("M", SimpleNamespace(genre="GARCONS"))


def test_genre_refuse():
    with pytest.raises(ErreurMetier):
        affectation.verifier_genre("M", SimpleNamespace(genre="FILLES"))


def test_chambre_utilisable_acceptee(monkeypatch):
    preparer(monkeypatch, utilisable=True)
    affectation.verifier_chambre_utilisable(None, 1)


def test_chambre_inutilisable_refusee(monkeypatch):
    preparer(monkeypatch, utilisable=False)
    with pytest.raises(ErreurMetier):
        affectation.verifier_chambre_utilisable(None, 1)


def test_capacite_avec_place_libre_acceptee():
    affectation.verifier_capacite(SimpleNamespace(capacite=3), 2)


def test_capacite_pleine_refusee():
    with pytest.raises(ErreurMetier):
        affectation.verifier_capacite(SimpleNamespace(capacite=3), 3)


def test_chambres_disponibles_bon_genre(monkeypatch):
    preparer(monkeypatch, genre_batiment="GARCONS")
    assert len(affectation.chambres_disponibles(None, "GARCONS")) == 1


def test_chambres_disponibles_mauvais_genre(monkeypatch):
    preparer(monkeypatch, genre_batiment="GARCONS")
    assert affectation.chambres_disponibles(None, "FILLES") == []


def test_inscription_valide(monkeypatch):
    ecritures = preparer(monkeypatch)
    resultat = affectation.inscrire_et_affecter(None, DONNEES, 1, "2026-10-01", 3)
    assert resultat == 10
    assert ecritures == ["resident", "affectation", "paiement"]


def test_inscription_refusee_n_ecrit_rien(monkeypatch):
    ecritures = preparer(monkeypatch, genre_batiment="FILLES")
    with pytest.raises(ErreurMetier):
        affectation.inscrire_et_affecter(None, DONNEES, 1, "2026-10-01", 3)
    assert ecritures == []
