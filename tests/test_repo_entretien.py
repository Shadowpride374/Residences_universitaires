import sqlite3

import pytest

from residences.enums import TypeCible
from residences.repositories.entretien_repo import (
    creer_intervention, lire_intervention, terminer_intervention,
    lister_interventions_ouvertes, creer_inspection, derniere_inspection,
    creer_renvoi, lister_renvois_resident, creer_remboursement,
    lister_remboursements)
from tests.outils import creer_cadre_minimal, nouveau_resident
