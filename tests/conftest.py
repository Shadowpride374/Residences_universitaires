"""prépare une base vide pour CHAQUE test"""
import pytest
from residences.database import get_connexion, creer_tables

@pytest.fixture
def conn():
    c = get_connexion(":memory:") # base en mémoire, détruite après le test
    creer_tables(c)
    yield c
    c.close()
