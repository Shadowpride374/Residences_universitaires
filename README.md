# Résidences universitaires

Sujet 4. Membres : Amoussou O'neile Michelle et Moussa Daouda Chamiya.

## Le service géré

Le service du logement attribue les chambres des résidences universitaires.
Il suit les séjours, les paiements et l'occupation des bâtiments.
Il organise les inspections et les travaux.
Il reloge ou rembourse les résidents quand un logement ferme.
Il peut renvoyer un résident pour un motif enregistré.

## Installation et lancement

```bash
uv sync
uv run pytest
uv run residences
uv run residences-rapport
uv run residences-rapport --base residences.db --dossier rapports
```

La base `residences.db` est créée au premier lancement. Pour les données d'essai,
choisir « Logement et argent », « Importer des résidents (CSV) », puis saisir
`donnees/residents.csv`. La dernière ligne est volontairement fautive.

La tâche automatique écrit le rapport et le graphique, journalise son déroulement
et renvoie 0 (succès) ou 1 (échec). Exemple cron, chaque lundi à 8 h :
`0 8 * * 1 cd /chemin/du/projet && uv run residences-rapport`

## Fonctions du menu

- Logement et argent : inscription, paiement, fin de séjour, statistiques, import CSV.
- Entretien et sanctions : inspection, interventions, renvoi, rapport et graphique.
- Consultation et gestion : lister, rechercher, modifier, ajouter, exporter.

## Règles de gestion

- Une chambre n'accueille jamais plus de résidents que sa capacité (3 ou 4).
- Un résident n'occupe qu'une chambre à la fois.
- Un bâtiment est réservé aux étudiantes ou aux étudiants.
- Une date de sortie ne précède pas la date d'entrée.
- Le premier paiement couvre au moins 3 mois, les suivants au moins 1 mois.
- Un logement en maintenance ou hors service ne reçoit personne.
- Un renvoi pour cause « AUTRE » exige une description.

## Organisation du code (`src/residences`)

- `models/` : classes du domaine et contrôles de leurs valeurs.
- `services/` : règles de gestion, statistiques, graphique, export, import.
- `repositories/` : requêtes SQL paramétrées.
- `stockage.py` : classe abstraite du stockage ; `bases.py` : version SQLite.
- `interface/` : menus et saisies.
- `taches/rapport_hebdo.py` : tâche automatique.
- `main.py` : menu principal.

## Tests

`uv run pytest` : 79 tests. Couverture :
`uv run --with pytest-cov pytest --cov=residences.models --cov=residences.services`

## Répartition du travail

D'après l'historique Git (à compléter par le groupe) :

- Michelle : relogement, inspections, menu entretien, passage à uv, importation CSV.
- Chamiya : affectation, paiement, statistiques, saisie, menu logement.

## Limites et extensions

- La classe abstraite couvre l'initialisation et les résidents ; les autres
  services utilisent directement la connexion SQLite.
- Pas de stockage PostgreSQL (non exigé pour un groupe de deux).
- La suppression n'est pas proposée : l'historique des séjours est conservé.
- Extensions : relogement avec historique, paiements, inspections, renvois.
