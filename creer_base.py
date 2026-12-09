import os
import sqlite3

FICHIER_BASE = "residences.db"
FICHIER_SCHEMA = "schema.sql"


def creer_base():
    if os.path.exists(FICHIER_BASE):
        os.remove(FICHIER_BASE)


with open(FICHIER_SCHEMA, encoding="utf-8") as f:
        texte_du_schema = f.read()
        conn = sqlite3.connect(FICHIER_BASE)

  try:
        
        conn.executescript(texte_du_schema)

     
        resultat = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        print("Base creee :", FICHIER_BASE)
        for ligne in resultat:
            print(" -", ligne[0])
    finally:
      
        conn.close()

if __name__ == "__main__":
    creer_base()