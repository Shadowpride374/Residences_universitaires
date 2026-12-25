
# main.py : point d'entrée du programme.
import os

from residences.config import NOM_BASE
from residences.database import get_connexion
from residences.init_db import main as initialiser_base
from residences.interface.saisie import saisir_entier
from residences.interface.menu_logement import afficher_menu_logement
from residences.interface.menu_entretien import afficher_menu_entretien


def main():
    if not os.path.exists(NOM_BASE):
       initialiser_base()

    conn = get_connexion()
    try:
        while True:
            print()
            print("===== RÉSIDENCES UNIVERSITAIRES =====")
            print("1) Logement et argent")
            print("2) Entretien et sanctions")
       
            print("0) Quitter")
            choix = saisir_entier("Votre choix", 0, 2)
            if choix == 0:
                break
            elif choix == 1:
                afficher_menu_logement(conn)
            elif choix == 2:
                afficher_menu_entretien(conn)
      
    finally:
        conn.close()
    print("Au revoir.")


if __name__ == "__main__":
    main()
