"""Création de la base de départ."""

import os
import sqlite3

from residences.config import (
    BATIMENTS_DEMO,
    CHAMBRES_PAR_STUDIO,
    NOM_BASE,
    STUDIOS_PAR_BATIMENT,
)
from residences.database import creer_tables, get_connexion
from residences.repositories.logement_repo import (
    creer_batiment,
    creer_chambre,
    creer_studio,
)


def generer_structure(conn: sqlite3.Connection) -> None:
    """Crée les bâtiments, studios et chambres."""
    numero_studio = 1  # numérotation continue sur tous les bâtiments à partir de 1
    compteur_chambres = 1
    for nom, genre in BATIMENTS_DEMO:
        batiment_id = creer_batiment(conn, nom, genre)
        for _ in range(STUDIOS_PAR_BATIMENT):
            studio_id = creer_studio(conn, batiment_id, numero_studio)
            for numero_chambre in range(1, CHAMBRES_PAR_STUDIO + 1):
                # une chambre sur trois a 3 places, les autres 4
                if compteur_chambres % 3 == 0:
                    capacite = 3
                else:
                    capacite = 4
                creer_chambre(conn, studio_id, numero_chambre, capacite)
                compteur_chambres = compteur_chambres + 1
            numero_studio = numero_studio + 1
    conn.commit()


def main() -> None:
    """Recrée la base de départ."""
    if os.path.exists(NOM_BASE):
        os.remove(NOM_BASE)  # on efface l'ancienne base et on ajoute la nouvelle'
    conn = get_connexion()
    creer_tables(conn)
    generer_structure(conn)
    conn.close()
    print("Base créée :", NOM_BASE)


if __name__ == "__main__":
    main()
