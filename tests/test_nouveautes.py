"""Tests des ajouts : stockage, gestion, export, validation et tâche."""

import json

import pytest

from residences.bases import StockageSQLite
from residences.erreurs import (
    CapaciteDepasseeError,
    DonneeInvalideError,
    ErreurIntrouvable,
    PaiementInsuffisantError,
)
from residences.models.logement import Chambre, Resident
from residences.services.entretien import ouvrir_intervention
from residences.services.exportation import (
    exporter_bilan_json,
    exporter_residents_csv,
)
from residences.services.paiement import verifier_nb_mois
from residences.services.patrimoine import ajouter_batiment, modifier_capacite
from residences.services.residents import modifier_resident
from residences.services.statistiques import resume_par_genre
from residences.taches.rapport_hebdo import main
from tests.outils import creer_cadre_minimal, inscrire


@pytest.fixture
def stockage(tmp_path):
    """Base temporaire initialisée."""
    base = StockageSQLite(str(tmp_path / "essai.db"))
    base.initialiser()
    yield base
    base.fermer()


def test_modifier_et_rechercher_un_resident(stockage):
    stockage.connexion.execute(
        "INSERT INTO Resident (matricule, nom, prenom, sexe, filiere, niveau, "
        "telephone) VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("T1", "Alpha", "Ali", "M", "Info", "L3", "00000001"),
    )
    modifier_resident(stockage, "T1", {"nom": "Beta", "prenom": ""})
    trouve = stockage.rechercher_residents("bet")[0]
    assert (trouve.nom, trouve.prenom) == ("Beta", "Ali")


def test_modifier_un_resident_inconnu(stockage):
    with pytest.raises(ErreurIntrouvable):
        modifier_resident(stockage, "ABSENT", {"nom": "X"})


def test_batiment_en_double_refuse(stockage):
    with pytest.raises(DonneeInvalideError):
        ajouter_batiment(stockage.connexion, "a", "GARCONS")


def test_capacite_sous_le_nombre_d_occupants(conn):
    cadre = creer_cadre_minimal(conn)
    for _ in range(4):
        inscrire(conn, cadre["chambre_g4"])
    with pytest.raises(CapaciteDepasseeError):
        modifier_capacite(conn, cadre["chambre_g4"], 3)


def test_chambre_incoherente_refusee():
    with pytest.raises(DonneeInvalideError):
        Chambre(1, 1, 1, 5, "BON_ETAT")


def test_resident_sans_nom_refuse():
    with pytest.raises(DonneeInvalideError):
        Resident(1, "T1", " ", "Ali", "M", "Info", "L3", "0", "ACTIF")


def test_date_d_intervention_invalide(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(DonneeInvalideError):
        ouvrir_intervention(
            conn, "CHAMBRE", cadre["chambre_g3"], "eau", "", "2026-10-01", "abc"
        )


def test_nombre_de_mois_demesure():
    with pytest.raises((DonneeInvalideError, PaiementInsuffisantError)):
        verifier_nb_mois(1_000_000, False)


def test_exportations(conn, tmp_path):
    creer_cadre_minimal(conn)
    assert exporter_residents_csv([], str(tmp_path / "r.csv")) == 0
    exporter_bilan_json(conn, str(tmp_path / "b.json"))
    bilan = json.loads((tmp_path / "b.json").read_text(encoding="utf-8"))
    assert len(bilan["batiments"]) == 2
    assert resume_par_genre(conn)["total"].sum() == 28


def test_tache_automatique(stockage, tmp_path):
    sortie = tmp_path / "sortie"
    code = main(["--base", str(tmp_path / "essai.db"), "--dossier", str(sortie)])
    assert code == 0
    assert (sortie / "occupation.png").is_file()


def test_tache_automatique_sans_base(tmp_path):
    assert main(["--base", str(tmp_path / "rien.db")]) == 1
