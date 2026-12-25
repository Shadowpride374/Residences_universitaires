"""Saisies au clavier."""

from collections.abc import Sequence

from residences.dates import en_date, en_texte


def saisir_texte(invite: str, obligatoire: bool = True) -> str:
    """Demande un texte. Redemande tant que c'est vide (si obligatoire)."""
    while True:
        texte = input(invite + " : ").strip()
        if texte != "" or not obligatoire:
            return texte
        print("  -> Ce champ est obligatoire.")


def saisir_entier(invite: str, minimum: int = 0, maximum: int = 1_000_000) -> int:
    """Demande un nombre entier valide (entre minimum et maximum)."""
    while True:
        texte = input(invite + " : ").strip()
        try:
            nombre = int(texte)
        except ValueError:
            print("  -> Tapez un nombre entier.")
            continue
        if minimum is not None and nombre < minimum:
            print("  -> Le nombre doit être au moins", minimum)
            continue
        if maximum is not None and nombre > maximum:
            print("  -> Le nombre doit être au plus", maximum)
            continue
        return nombre


def saisir_date(invite: str, defaut: str | None = None) -> str:
    """Demande une date AAAA-MM-JJ. Renvoie un TEXTE "AAAA-MM-JJ".
    Si l'utilisateur tape Entrée et qu'il y a une valeur par défaut,
    on renvoie la valeur par défaut."""
    while True:
        message = invite + " (AAAA-MM-JJ)"
        if defaut is not None:
            message = message + " [Entrée = " + defaut + "]"
        texte = input(message + " : ").strip()
        if texte == "" and defaut is not None:
            return defaut
        try:
            jour = en_date(texte)
        except ValueError:
            print("  -> Date invalide. Exemple : 2026-12-31")
            continue
        if 2000 <= jour.year <= 2100:
            return en_texte(jour)
        print("  -> L'année doit être entre 2000 et 2100.")


def choisir_dans_liste(invite: str, options: Sequence[object]) -> int:
    """Affiche les options numérotées (1, 2, 3...) et renvoie
    la POSITION choisie dans la liste (0 pour la première)."""
    print(invite)
    numero = 1
    for option in options:
        print("  " + str(numero) + ") " + str(option))
        numero = numero + 1
    choix = saisir_entier("Votre choix", 1, len(options))
    return choix - 1
