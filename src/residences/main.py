"""Point d'entrée : menu principal de l'application."""

import sqlite3

from residences.bases import StockageSQLite
from residences.interface.menu_entretien import afficher_menu_entretien
from residences.interface.menu_gestion import afficher_menu_gestion
from residences.interface.menu_logement import afficher_menu_logement
from residences.interface.saisie import saisir_entier


def _boucle(stockage: StockageSQLite) -> None:
    """Affiche le menu principal jusqu'à ce que l'utilisateur quitte."""
    while True:
        print("\n===== RÉSIDENCES UNIVERSITAIRES =====")
        print("1) Logement et argent")
        print("2) Entretien et sanctions")
        print("3) Consultation et gestion")
        print("0) Quitter")
        choix = saisir_entier("Votre choix", 0, 3)
        if choix == 0:
            return
        if choix == 1:
            afficher_menu_logement(stockage.connexion)
        elif choix == 2:
            afficher_menu_entretien(stockage.connexion)
        else:
            afficher_menu_gestion(stockage)


def main() -> None:
    """Ouvre la base (créée au besoin) et lance le menu."""
    try:
        stockage = StockageSQLite()
        try:
            if not stockage.est_initialise():
                stockage.initialiser()
            _boucle(stockage)
        finally:
            stockage.fermer()
    except KeyboardInterrupt, EOFError:
        print()
    except sqlite3.Error as erreur:
        print("Problème avec la base de données :", erreur)
        return
    print("Au revoir.")


if __name__ == "__main__":
    main()
