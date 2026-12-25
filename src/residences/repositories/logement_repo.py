from residences.config import CAPACITES_VALIDES
from residences.erreurs import DonneeInvalideError
from residences.models.logement import (
    Affectation,
    Batiment,
    Chambre,
    Paiement,
    Resident,
    Studio,
)


# ---------------------------------------------------------------
# BÂTIMENTS
# ---------------------------------------------------------------
def creer_batiment(conn, nom, genre):
    """Insère un bâtiment et renvoie son id."""
    curseur = conn.execute(
        "INSERT INTO Batiment (nom, genre) VALUES (?, ?)", (nom, genre)
    )
    return curseur.lastrowid


def lire_batiment(conn, batiment_id):
    """Renvoie un Batiment, ou None s'il n'existe pas."""
    ligne = conn.execute(
        "SELECT * FROM Batiment WHERE id = ?", (batiment_id,)
    ).fetchone()
    if ligne is None:
        return None
    return Batiment.from_row(ligne)


def lister_batiments(conn):
    """Renvoie la liste de tous les bâtiments."""
    lignes = conn.execute("SELECT * FROM Batiment ORDER BY id").fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Batiment.from_row(ligne))
    return resultat


def modifier_etat_batiment(conn, batiment_id, etat):
    """Change l'état d'un bâtiment."""
    conn.execute("UPDATE Batiment SET etat = ? WHERE id = ?", (etat, batiment_id))


# ---------------------------------------------------------------
# STUDIOS
# ---------------------------------------------------------------
def creer_studio(conn, batiment_id, numero):
    """Insère un studio et renvoie son id."""
    curseur = conn.execute(
        "INSERT INTO Studio (batiment_id, numero) VALUES (?, ?)", (batiment_id, numero)
    )
    return curseur.lastrowid


def lire_studio(conn, studio_id):
    ligne = conn.execute("SELECT * FROM Studio WHERE id = ?", (studio_id,)).fetchone()
    if ligne is None:
        return None
    return Studio.from_row(ligne)


def chercher_studio_par_numero(conn, numero):
    """Les numéros de studio sont uniques (1 à 150)."""
    ligne = conn.execute("SELECT * FROM Studio WHERE numero = ?", (numero,)).fetchone()
    if ligne is None:
        return None
    return Studio.from_row(ligne)


def lister_studios_batiment(conn, batiment_id):
    lignes = conn.execute(
        "SELECT * FROM Studio WHERE batiment_id = ? ORDER BY numero", (batiment_id,)
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Studio.from_row(ligne))
    return resultat


def modifier_etat_studio(conn, studio_id, etat):
    conn.execute("UPDATE Studio SET etat = ? WHERE id = ?", (etat, studio_id))


# ---------------------------------------------------------------
# CHAMBRES
# ---------------------------------------------------------------
def creer_chambre(conn, studio_id, numero, capacite):
    """Insère une chambre. La capacité doit être 3 ou 4."""
    if capacite not in CAPACITES_VALIDES:
        raise DonneeInvalideError(
            "Capacité interdite : " + str(capacite) + " (3 ou 4 seulement)"
        )
    curseur = conn.execute(
        "INSERT INTO Chambre (studio_id, numero, capacite) VALUES (?, ?, ?)",
        (studio_id, numero, capacite),
    )
    return curseur.lastrowid


def lire_chambre(conn, chambre_id):
    ligne = conn.execute("SELECT * FROM Chambre WHERE id = ?", (chambre_id,)).fetchone()
    if ligne is None:
        return None
    return Chambre.from_row(ligne)


def lister_chambres_studio(conn, studio_id):
    lignes = conn.execute(
        "SELECT * FROM Chambre WHERE studio_id = ? ORDER BY numero", (studio_id,)
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Chambre.from_row(ligne))
    return resultat


def lister_chambres_batiment(conn, batiment_id):
    """Toutes les chambres d'un bâtiment (jointure avec studio)."""
    lignes = conn.execute(
        "SELECT Chambre.* FROM Chambre "
        "JOIN Studio ON Chambre.studio_id = Studio.id "
        "WHERE Studio.batiment_id = ? "
        "ORDER BY Studio.numero, Chambre.numero",
        (batiment_id,),
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Chambre.from_row(ligne))
    return resultat


def lister_toutes_les_chambres(conn):
    lignes = conn.execute("SELECT * FROM Chambre ORDER BY id").fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Chambre.from_row(ligne))
    return resultat


def modifier_etat_chambre(conn, chambre_id, etat):
    conn.execute("UPDATE Chambre SET etat = ? WHERE id = ?", (etat, chambre_id))


def lire_batiment_de_chambre(conn, chambre_id):
    """Renvoie le Batiment qui contient la chambre (via son studio)."""
    ligne = conn.execute(
        "SELECT Batiment.* FROM Batiment "
        "JOIN Studio ON Studio.batiment_id = Batiment.id "
        "JOIN Chambre ON Chambre.studio_id = Studio.id "
        "WHERE Chambre.id = ?",
        (chambre_id,),
    ).fetchone()
    if ligne is None:
        return None
    return Batiment.from_row(ligne)


def compter_occupants(conn, chambre_id):
    """Nombre d'affectations actives (sans date de sortie) dans la chambre."""
    ligne = conn.execute(
        "SELECT COUNT(*) FROM Affectation WHERE chambre_id = ? AND date_sortie IS NULL",
        (chambre_id,),
    ).fetchone()
    return ligne[0]


# ---------------------------------------------------------------
# RÉSIDENTS
# ---------------------------------------------------------------
COLONNES_FACULTATIVES = [
    "date_naissance",
    "lieu_naissance",
    "nationalite",
    "annee_universitaire",
    "date_inscription",
    "photo",
]


def creer_resident(
    conn, matricule, nom, prenom, sexe, filiere, niveau, telephone, **facultatifs
):
    """Insère un résident et renvoie son id"""
    if chercher_resident_par_matricule(conn, matricule) is not None:
        raise DonneeInvalideError("Matricule déjà utilisé : " + str(matricule))

    colonnes = ["matricule", "nom", "prenom", "sexe", "filiere", "niveau", "telephone"]
    valeurs = [matricule, nom, prenom, sexe, filiere, niveau, telephone]

    for cle, valeur in facultatifs.items():
        if cle not in COLONNES_FACULTATIVES:
            raise DonneeInvalideError("Champ inconnu : " + cle)
        colonnes.append(cle)
        valeurs.append(valeur)

    marques = []
    for _ in colonnes:
        marques.append("?")
    requete = (
        "INSERT INTO Resident ("
        + ", ".join(colonnes)
        + ") VALUES ("
        + ", ".join(marques)
        + ")"
    )
    curseur = conn.execute(requete, valeurs)
    return curseur.lastrowid


def lire_resident(conn, resident_id):
    ligne = conn.execute(
        "SELECT * FROM Resident WHERE id = ?", (resident_id,)
    ).fetchone()
    if ligne is None:
        return None
    return Resident.from_row(ligne)


def chercher_resident_par_matricule(conn, matricule):
    ligne = conn.execute(
        "SELECT * FROM Resident WHERE matricule = ?", (matricule,)
    ).fetchone()
    if ligne is None:
        return None
    return Resident.from_row(ligne)


def lister_residents_actifs(conn):
    lignes = conn.execute(
        "SELECT * FROM Resident WHERE statut = 'ACTIF' ORDER BY nom"
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Resident.from_row(ligne))
    return resultat


def modifier_statut_resident(conn, resident_id, statut):
    conn.execute("UPDATE Resident SET statut = ? WHERE id = ?", (statut, resident_id))


# ---------------------------------------------------------------
# AFFECTATIONS
# ---------------------------------------------------------------
def creer_affectation(
    conn, resident_id, chambre_id, date_entree, date_sortie_prevue=None
):
    """Insère une affectation active (sans date de sortie)."""
    curseur = conn.execute(
        "INSERT INTO Affectation (resident_id, chambre_id, date_entree, "
        "date_sortie_prevue) VALUES (?, ?, ?, ?)",
        (resident_id, chambre_id, date_entree, date_sortie_prevue),
    )
    return curseur.lastrowid


def lire_affectation(conn, affectation_id):
    ligne = conn.execute(
        "SELECT * FROM Affectation WHERE id = ?", (affectation_id,)
    ).fetchone()
    if ligne is None:
        return None
    return Affectation.from_row(ligne)


def lire_affectation_active(conn, resident_id):
    """L'affectation sans date de sortie du résident, ou None."""
    ligne = conn.execute(
        "SELECT * FROM Affectation WHERE resident_id = ? AND date_sortie IS NULL",
        (resident_id,),
    ).fetchone()
    if ligne is None:
        return None
    return Affectation.from_row(ligne)


def lister_affectations_actives(conn):
    lignes = conn.execute(
        "SELECT * FROM Affectation WHERE date_sortie IS NULL ORDER BY id"
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Affectation.from_row(ligne))
    return resultat


def lister_affectations_actives_chambre(conn, chambre_id):
    lignes = conn.execute(
        "SELECT * FROM Affectation WHERE chambre_id = ? AND date_sortie IS NULL",
        (chambre_id,),
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Affectation.from_row(ligne))
    return resultat


def terminer_affectation(conn, affectation_id, date_sortie, motif_fin):
    """Renseigne la date de sortie ET le motif (toujours ensemble)."""
    conn.execute(
        "UPDATE Affectation SET date_sortie = ?, motif_fin = ? WHERE id = ?",
        (date_sortie, motif_fin, affectation_id),
    )


def lier_affectation_suivante(conn, ancienne_id, nouvelle_id):
    """Utile au relogement : l'ancienne affectation pointe vers la nouvelle."""
    conn.execute(
        "UPDATE Affectation SET affectation_suivante_id = ? WHERE id = ?",
        (nouvelle_id, ancienne_id),
    )


def lister_chaine_sejour(conn, affectation_id):
    """Renvoie les ids de toutes les affectations liées par des relogements
    de la plus ancienne à la plus récente."""
    debut = affectation_id
    while True:
        ligne = conn.execute(
            "SELECT id FROM Affectation WHERE affectation_suivante_id = ?", (debut,)
        ).fetchone()
        if ligne is None:
            break
        debut = ligne["id"]

    chaine = [debut]
    courant = debut
    while True:
        ligne = conn.execute(
            "SELECT affectation_suivante_id FROM Affectation WHERE id = ?", (courant,)
        ).fetchone()
        suivante = ligne["affectation_suivante_id"]
        if suivante is None:
            break
        chaine.append(suivante)
        courant = suivante
    return chaine


def lister_affectations_finissant(conn, date_debut, date_fin):
    """Affectations actives dont la sortie prévue est entre les deux dates
    (comprises). Elle envoie une liste de dictionnaires avec le nom du résident."""
    lignes = conn.execute(
        "SELECT Affectation.id AS affectation_id, Affectation.resident_id, "
        "Affectation.chambre_id, Affectation.date_sortie_prevue, "
        "Resident.nom, Resident.prenom "
        "FROM Affectation JOIN Resident ON Resident.id = Affectation.resident_id "
        "WHERE Affectation.date_sortie IS NULL "
        "AND Affectation.date_sortie_prevue IS NOT NULL "
        "AND Affectation.date_sortie_prevue >= ? "
        "AND Affectation.date_sortie_prevue <= ? "
        "ORDER BY Affectation.date_sortie_prevue",
        (date_debut, date_fin),
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(dict(ligne))
    return resultat


# ---------------------------------------------------------------
# PAIEMENTS
# ---------------------------------------------------------------
def creer_paiement(conn, affectation_id, date_paiement, nb_mois, montant):
    curseur = conn.execute(
        "INSERT INTO Paiement (affectation_id, date_paiement, nb_mois, montant) "
        "VALUES (?, ?, ?, ?)",
        (affectation_id, date_paiement, nb_mois, montant),
    )
    return curseur.lastrowid


def lister_paiements(conn, affectation_id):
    lignes = conn.execute(
        "SELECT * FROM Paiement WHERE affectation_id = ? ORDER BY id", (affectation_id,)
    ).fetchall()
    resultat = []
    for ligne in lignes:
        resultat.append(Paiement.from_row(ligne))
    return resultat


def total_mois_payes(conn, affectation_id):
    """Somme des mois payés sur toute la chaîne de séjour."""
    total = 0
    for id_affectation in lister_chaine_sejour(conn, affectation_id):
        for paiement in lister_paiements(conn, id_affectation):
            total = total + paiement.nb_mois
    return total


def somme_paiements(conn, date_debut=None, date_fin=None):
    """Somme des paiements (entre deux dates facultatives)."""
    requete = "SELECT COALESCE(SUM(montant), 0) FROM Paiement WHERE 1 = 1"
    valeurs = []
    if date_debut is not None:
        requete = requete + " AND date_paiement >= ?"
        valeurs.append(date_debut)
    if date_fin is not None:
        requete = requete + " AND date_paiement <= ?"
        valeurs.append(date_fin)
    return conn.execute(requete, valeurs).fetchone()[0]


def lister_elements_hors_service(conn):
    """Liste de textes : bâtiments, studios et chambres HORS_SERVICE"""
    resultat = []
    lignes = conn.execute(
        "SELECT nom FROM Batiment WHERE etat = 'HORS_SERVICE' ORDER BY nom"
    ).fetchall()
    for ligne in lignes:
        resultat.append("Bâtiment " + ligne["nom"])
    lignes = conn.execute(
        "SELECT numero FROM Studio WHERE etat = 'HORS_SERVICE' ORDER BY numero"
    ).fetchall()
    for ligne in lignes:
        resultat.append("Studio " + str(ligne["numero"]))
    lignes = conn.execute(
        "SELECT Studio.numero AS numero_studio, Chambre.numero AS numero_chambre "
        "FROM Chambre JOIN Studio ON Chambre.studio_id = Studio.id "
        "WHERE Chambre.etat = 'HORS_SERVICE' "
        "ORDER BY Studio.numero, Chambre.numero"
    ).fetchall()
    for ligne in lignes:
        resultat.append(
            "Studio "
            + str(ligne["numero_studio"])
            + " chambre "
            + str(ligne["numero_chambre"])
        )
    return resultat
