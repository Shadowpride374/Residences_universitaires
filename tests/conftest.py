"""prépare une base vide pour CHAQUE test"""

import pytest

from residences.database import creer_tables, get_connexion


@pytest.fixture
def conn():
    c = get_connexion(":memory:")  # base en mémoire, détruite après le test
    creer_tables(c)
    yield c
    c.close()
