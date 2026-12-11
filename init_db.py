import sqlite3

#--------------------INITIALISATION DES VARIABLES GLOBALES -------------------------#

NOMBRES_CHAMBRES_PAR_STUDIO = 2
NOMBRES_STUDIOS_PAR_BATIMENT = 30
FICHIER_BASE = "residences.db"

# ----- On utilise Batiment_Demo comme une liste de 10 tuples . UN tuple contient("Lettre de chambre","Genre ")

BATIMENTS_DEMO = [
    ("A","F"), ("B","F"), ("C","F"), ("D","F"), ("E","F"),
    ("V","M"),("W","M"),("X","M"), ("Y","M"), ("Z","M")
]

def remplir_batiments(conn):

    for nom, genre in BATIMENTS_DEMO : 
        conn.execute(
            "INSERT INTO Batiment (nom, genre, etat) VALUES (?, ?, ?)",
            (nom, genre, "Bon Etat")
        ) 


def remplir_studios(conn):

    batiments = conn.execute("SELECT id FROM Batiment ORDER BY id").fetchall()
    numero  = 1
    for(batiment_id,) in batiments : 
         for _ in range(NOMBRES_STUDIOS_PAR_BATIMENT):
            conn.execute(
                "INSERT INTO Studio (batiment_id, numero, etat) VALUES (?, ?, ?)",
                (batiment_id, numero, "Bon Etat")
            )
            numero += 1


def remplir_chambres(conn):

    chambre = conn.execute("Select id from studio order by id").fetchall()
    compteur = 1
    for (studio_id,) in studio:
        for numero in range(1, CHAMBRES_PAR_STUDIO + 1):
            if compteur % 3 == 0:
                capacite = 3
            else:
                capacite = 4

            conn.execute(
                "INSERT INTO Chambre (studio_id, numero, capacite, etat) VALUES (?, ?, ?, ?)",
                (studio_id, numero, capacite, "Bon Etat")
            )
            compteur += 1


def init_db():
    conn = sqlite3.connect(FICHIER_BASE)
    try:
        conn.execute("PRAGMA foreign_keys = ON")

        remplir_batiments(conn)
        remplir_studios(conn)
        remplir_chambres(conn)

        conn.commit()
        print("Base remplie :", FICHIER_BASE)
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()