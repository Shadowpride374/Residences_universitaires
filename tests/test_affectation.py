from types import SimpleNamespace

import pytest

from residences.erreurs import ErreurMetier
from residences.services import affectation


def test_genre_identique_accepte():
    resident = SimpleNamespace(genre="F")
    batiment = SimpleNamespace(genre="F")
    affectation.verifier_genre(resident, batiment)


def test_genre_different_refuse():
    resident = SimpleNamespace(genre="M")
    batiment = SimpleNamespace(genre="F")
    with pytest.raises(ErreurMetier):
        affectation.verifier_genre(resident, batiment)


def test_capacite_avec_place_libre_accepte():
    chambre = SimpleNamespace(nb_places=2)
    affectation.verifier_capacite(chambre, 1)


def test_capacite_pleine_refuse():
    chambre = SimpleNamespace(nb_places=2)
    with pytest.raises(ErreurMetier):
        affectation.verifier_capacite(chambre, 2)