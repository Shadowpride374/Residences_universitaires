
# main.py : point d'entrée du programme.
import os

from residences.config import NOM_BASE
from residences.database import get_connexion
from residences.interface.saisie import saisir_entier
from residences.interface.menu_logement import afficher_menu_logement
from residences.interface.menu_entretien import afficher_menu_entretien


def main():
    if not os.path.exists(NOM_BASE):
        print("La base n'existe pas. Lancez d'abord :  python init_db.py")
        return

    conn = get_connexion()
    try:
        while True:
            print()
            print("===== RÉSIDENCES UNIVERSITAIRES =====")
            print("1) Logement et argent")
            print("2) Entretien et sanctions")
            print("3) Planifier le rapport hebdomadaire (reste ouvert)")
            print("0) Quitter")
            choix = saisir_entier("Votre choix", 0, 3)
            if choix == 0:
                break
            elif choix == 1:
                afficher_menu_logement(conn)
            elif choix == 2:
                afficher_menu_entretien(conn)
            elif choix == 3:
                from residences.taches.rapport_hebdo import planifier_rapport_hebdo
                planifier_rapport_hebdo()
    finally:
        conn.close()
    print("Au revoir.")


if __name__ == "__main__":
    main()