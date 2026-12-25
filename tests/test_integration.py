# Les 11 scénarios d'intégration : A et B ensemble.
import pytest

import residences.taches.rapport_hebdo as rapport
from residences.enums import (
    CauseInspection,
    CauseRenvoi,
    Decision,
    Etat,
    TypeCible,
    TypeInspection,
)
from residences.erreurs import (
    CapaciteDepasseeError,
    GenreIncompatibleError,
    LogementIndisponibleError,
    PaiementInsuffisantError,
)
from residences.repositories.logement_repo import (
    chercher_resident_par_matricule,
    lire_affectation,
    lire_affectation_active,
    lire_resident,
    modifier_etat_batiment,
    modifier_etat_chambre,
    modifier_etat_studio,
)
from residences.services.affectation import inscrire_et_affecter
from residences.services.graphique import generer_graphique
from residences.services.inspection import enregistrer_inspection
from residences.services.paiement import date_paye_jusqu_au
from residences.services.renvoi import renvoyer_resident
from tests.outils import creer_cadre_minimal, inscrire


def donnees(matricule, sexe="M"):
    return {
        "matricule": matricule,
        "nom": "Test",
        "prenom": "Int",
        "sexe": sexe,
        "filiere": "Info",
        "niveau": "L1",
        "telephone": "90000000",
    }


def test_1_inscription_avec_3_mois(conn):
    cadre = creer_cadre_minimal(conn)
    _resident_id, aff_id = inscrire(conn, cadre["chambre_g4"], "M", "2026-10-01", 3)
    assert lire_affectation(conn, aff_id) is not None
    assert date_paye_jusqu_au(conn, aff_id) == "2026-12-31"


def test_2_garcon_dans_batiment_de_filles(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(GenreIncompatibleError), conn:
        inscrire_et_affecter(
            conn, donnees("I2", "M"), cadre["chambre_f3"], "2026-10-01", 3
        )
    assert chercher_resident_par_matricule(conn, "I2") is None


def test_3_montants_du_premier_paiement(conn):
    cadre = creer_cadre_minimal(conn)
    with pytest.raises(PaiementInsuffisantError):
        inscrire_et_affecter(conn, donnees("I3a"), cadre["chambre_g4"], "2026-10-01", 2)
    aff_id = inscrire_et_affecter(
        conn, donnees("I3b"), cadre["chambre_g4"], "2026-10-01", 9
    )
    ligne = conn.execute(
        "SELECT montant FROM Paiement WHERE affectation_id = ?", (aff_id,)
    ).fetchone()
    assert ligne["montant"] == 90000


def test_4_chambre_pleine(conn):
    cadre = creer_cadre_minimal(conn)
    for _ in range(3):
        inscrire(conn, cadre["chambre_g3"])
    with pytest.raises(CapaciteDepasseeError):
        inscrire_et_affecter(conn, donnees("I4"), cadre["chambre_g3"], "2026-10-01", 3)


def test_5_maintenance_chambre_studio_batiment(conn):
    cadre = creer_cadre_minimal(conn)
    modifier_etat_chambre(conn, cadre["chambre_g3"], Etat.EN_MAINTENANCE)
    with pytest.raises(LogementIndisponibleError):
        inscrire_et_affecter(conn, donnees("I5a"), cadre["chambre_g3"], "2026-10-01", 3)
    modifier_etat_chambre(conn, cadre["chambre_g3"], Etat.BON_ETAT)
    modifier_etat_studio(conn, cadre["studio_g1"], Etat.EN_MAINTENANCE)
    with pytest.raises(LogementIndisponibleError):
        inscrire_et_affecter(conn, donnees("I5b"), cadre["chambre_g3"], "2026-10-01", 3)
    modifier_etat_studio(conn, cadre["studio_g1"], Etat.BON_ETAT)
    modifier_etat_batiment(conn, cadre["bat_g"], Etat.EN_MAINTENANCE)
    with pytest.raises(LogementIndisponibleError):
        inscrire_et_affecter(conn, donnees("I5c"), cadre["chambre_g3"], "2026-10-01", 3)


def test_6_inspection_infrastructure_avec_chambre_libre(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 3)
    avant = date_paye_jusqu_au(conn, aff_id)
    with conn:
        enregistrer_inspection(
            conn,
            TypeCible.CHAMBRE,
            cadre["chambre_g3"],
            TypeInspection.SECURITE,
            "2026-11-01",
            "Inspecteur",
            Decision.FERMER,
            CauseInspection.INFRASTRUCTURE,
        )
    ancienne = lire_affectation(conn, aff_id)
    nouvelle = lire_affectation_active(conn, resident_id)
    assert ancienne.motif_fin == "RELOGEMENT"
    assert ancienne.affectation_suivante_id == nouvelle.id
    assert date_paye_jusqu_au(conn, nouvelle.id) == avant


def test_7_inspection_infrastructure_sans_chambre_libre(conn):
    cadre = creer_cadre_minimal(conn)
    _resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 6)

    for _ in range(4):
        inscrire(conn, cadre["chambre_g4"])
    for _ in range(3):
        inscrire(conn, cadre["chambre_g3b"])
    for _ in range(4):
        inscrire(conn, cadre["chambre_g4b"])
    with conn:
        enregistrer_inspection(
            conn,
            TypeCible.CHAMBRE,
            cadre["chambre_g3"],
            TypeInspection.SECURITE,
            "2026-12-10",
            "Inspecteur",
            Decision.FERMER,
            CauseInspection.INFRASTRUCTURE,
        )
    assert lire_affectation(conn, aff_id).motif_fin == "FERMETURE_SANS_SOLUTION"
    ligne = conn.execute("SELECT montant FROM Remboursement").fetchone()
    assert ligne["montant"] == 3 * 10000


def test_8_batiment_hors_service(conn):
    cadre = creer_cadre_minimal(conn)
    _r1, _a1 = inscrire(conn, cadre["chambre_g3"])
    _r2, _a2 = inscrire(conn, cadre["chambre_g4b"])
    with conn:
        bilan = enregistrer_inspection(
            conn,
            TypeCible.BATIMENT,
            cadre["bat_g"],
            TypeInspection.SECURITE,
            "2026-11-01",
            "Inspecteur",
            Decision.FERMER,
            CauseInspection.INFRASTRUCTURE,
        )
    assert len(bilan["relogements"]) == 2
    for resident_id, resultat in bilan["relogements"]:
        assert resultat == "REMBOURSE"


def test_9_cause_residents_2_sur_4(conn):
    cadre = creer_cadre_minimal(conn)
    ids = []
    for _ in range(4):
        resident_id, _aff_id = inscrire(conn, cadre["chambre_g4"])
        ids.append(resident_id)
    with conn:
        enregistrer_inspection(
            conn,
            TypeCible.CHAMBRE,
            cadre["chambre_g4"],
            TypeInspection.ROUTINE,
            "2026-11-01",
            "Inspecteur",
            Decision.METTRE_EN_MAINTENANCE,
            CauseInspection.RESIDENTS,
            ids[:2],
            "Dégâts",
            CauseRenvoi.DEGRADATION,
        )
    statuts = []
    for resident_id in ids:
        statuts.append(lire_resident(conn, resident_id).statut)
    assert statuts == ["RENVOYE", "RENVOYE", "ACTIF", "ACTIF"]


def test_10_renvoi_hors_inspection(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"])
    with conn:
        renvoyer_resident(
            conn,
            resident_id,
            CauseRenvoi.COMPORTEMENT,
            "Bruit",
            "2026-11-05",
            "Directeur",
        )
    assert lire_affectation(conn, aff_id).motif_fin == "RENVOI"
    assert lire_resident(conn, resident_id).statut == "RENVOYE"
    ligne = conn.execute("SELECT COUNT(*) FROM Remboursement").fetchone()
    assert ligne[0] == 0


def test_11_rapport_hebdomadaire(conn, tmp_path, monkeypatch):
    cadre = creer_cadre_minimal(conn)

    inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 3)
    monkeypatch.setattr(rapport, "DOSSIER_RAPPORTS", str(tmp_path))

    donnees_rapport = rapport.collecter_donnees_rapport(conn, "2026-12-20")
    texte = rapport.generer_rapport_texte(donnees_rapport, "2026-12-20")
    chemin = rapport.sauvegarder_rapport(texte, "2026-12-20")

    with open(chemin, encoding="utf-8") as fichier:
        contenu = fichier.read()
    assert "PLACES PAR BÂTIMENT" in contenu
    assert "2026-12-31" in contenu  # sortie sous 15 jours
    assert len(donnees_rapport["sorties_proches"]) == 1

    chemin_image = generer_graphique(conn, str(tmp_path / "occupation.png"))
    import os

    assert os.path.getsize(chemin_image) > 0
