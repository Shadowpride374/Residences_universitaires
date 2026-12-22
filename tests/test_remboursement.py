from residences.services.remboursement import (
    mois_restants, calculer_remboursement, rembourser)
from tests.outils import creer_cadre_minimal, inscrire


def test_exemple_du_guide(conn):
   
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 6)
   
    assert mois_restants(conn, aff_id, "2026-12-10") == 3
    assert calculer_remboursement(conn, aff_id, "2026-12-10") == 30000
 # On fait une entree le 1er octobre, et on maye 6 mois -> payé jusqu'au 31 mars
  # départ le 10 décembre , il reste janvier, février, mars donc 3 mois

def test_depart_le_dernier_jour_de_couverture(conn):
    cadre = creer_cadre_minimal(conn)
    resident_id, aff_id = inscrire(conn, cadre["chambre_g3"], "M", "2026-10-01", 3)
    assert mois_restants(conn, aff_id, "2026-12-31") == 0
