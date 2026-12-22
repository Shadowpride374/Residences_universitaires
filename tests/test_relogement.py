#importation des fonctions nécéssaires aux tests
from residences.enums import TypeCible, Etat
from residences.repositories.logement_repo import (
    lire_affectation, lire_affectation_active, lire_resident, lister_paiements)
from residences.services.etat import changer_etat
from residences.services.paiement import date_paye_jusqu_au
from residences.services.relogement import (
    residents_concernes, traiter_fermeture)
from tests.outils import creer_cadre_minimal, inscrire


def test_relogement_meme_genre_sans_nouveau_paiement(conn):
    cadre = creer_cadre_minimal(conn)
  # creer une affectation de tests
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 3)
    avant = date_paye_jusqu_au(conn, aff_id)

    # on ferme la chambre : traiter_fermeture reloge
    changer_etat(conn, TypeCible.CHAMBRE, cadre["chambre_g3"], Etat.HORS_SERVICE)
    bilan = traiter_fermeture(conn, TypeCible.CHAMBRE, cadre["chambre_g3"], "2026-11-01")

    assert bilan == [(resident_id, "RELOGE")]
    ancienne = lire_affectation(conn, aff_id)
    assert ancienne.motif_fin == "RELOGEMENT"
    assert ancienne.affectation_suivante_id is not None

    nouvelle = lire_affectation_active(conn, resident_id)
    assert nouvelle.id == ancienne.affectation_suivante_id
    assert nouvelle.chambre_id != cadre["chambre_g3"]
    assert lister_paiements(conn, nouvelle.id) == []        
    assert date_paye_jusqu_au(conn, nouvelle.id) == avant    

