from residences.repositories.logement_repo import chercher_resident_par_matricule
from residences.services.importation import importer_residents
from tests.outils import creer_cadre_minimal

ENTETE = (
    "matricule,nom,prenom,sexe,filiere,niveau,telephone,"
    "studio,chambre,date_entree,nb_mois\n"
)


def ecrire_csv(tmp_path, *lignes):
    chemin = tmp_path / "residents.csv"
    chemin.write_text(ENTETE + "\n".join(lignes), encoding="utf-8")
    return str(chemin)


def test_import_ligne_correcte(conn, tmp_path):
    creer_cadre_minimal(conn)
    conn.commit()  # sinon un rejet annulerait aussi les bâtiments
    chemin = ecrire_csv(tmp_path, "T1,Alpha,Ali,M,Info,L3,00000001,1,1,2026-10-01,3")

    assert importer_residents(conn, chemin) == (1, [])
    assert chercher_resident_par_matricule(conn, "T1") is not None


def test_import_ecarte_les_lignes_fautives(conn, tmp_path):
    creer_cadre_minimal(conn)
    conn.commit()
    chemin = ecrire_csv(
        tmp_path,
        "T2,Delta,Awa,F,Info,L3,00000002,1,1,2026-10-01,3",
        "T3,Omega,Issa,M,Info,L2,00000003,1,1,2026-10-01,abc",
        "T4,Beta,Ali,M,Info,L2,00000004,1,1,2026-10-01,3",
    )

    importes, rejets = importer_residents(conn, chemin)

    assert importes == 1
    assert [numero for numero, _ in rejets] == [2, 3]
    assert chercher_resident_par_matricule(conn, "T2") is None
