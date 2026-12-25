# Résidences universitaires

Sujet 4 : Residences Universitaires
Membres : 
Amoussou O'neile Michelle 
Moussa Daouda Chamsiya.

## Le service géré

Notre application aide le service du logement à gérer les résidences universitaires.
On peut inscrire les résidents, leur donner une chambre et suivre leurs paiements.
On suit aussi les inspections et les travaux.
Quand un logement ferme, le résident est relogé ou remboursé.
Un résident peut aussi être renvoyé, avec un motif.

## Installation et lancement

```bash
uv sync
uv run pytest
uv run residences
```

La base `residences.db` est créée au premier lancement.
Pour charger les données d'essai, aller dans « Logement et argent », puis
« Importer des résidents (CSV) » et taper `donnees/residents.csv`.
La dernière ligne du fichier contient une erreur exprès, pour montrer qu'elle est rejetée.

La tâche automatique se lance avec :

```bash
uv run residences-rapport
uv run residences-rapport --base residences.db --dossier rapports
```

Elle écrit le rapport et le graphique. Elle renvoie 0 si tout va bien et 1 sinon.
Pour la lancer chaque lundi à 8 h avec cron :
`0 8 * * 1 cd /chemin/du/projet && uv run residences-rapport`

## Fonctions du menu

- Logement et argent : inscription, paiement, fin de séjour, statistiques, import CSV.
- Entretien et sanctions : inspection, interventions, renvoi, rapport et graphique.
- Consultation et gestion : lister, rechercher, modifier, ajouter, exporter.

## Règles de gestion

- Une chambre ne reçoit pas plus de résidents que sa capacité (3 ou 4).
- Un résident n'occupe qu'une chambre à la fois.
- Un bâtiment est réservé aux étudiantes ou aux étudiants.
- La date de sortie ne peut pas être avant la date d'entrée.
- Le premier paiement couvre au moins 3 mois, les suivants au moins 1 mois.
- On ne peut pas loger quelqu'un dans un logement en maintenance ou hors service.
- Pour un renvoi avec la cause « AUTRE », il faut écrire une description.

## Organisation du code (`src/residences`)

- `models/` : les classes et la vérification de leurs valeurs.
- `services/` : les règles de gestion, les statistiques, le graphique, l'import et l'export.
- `repositories/` : les requêtes SQL.
- `stockage.py` et `bases.py` : la classe abstraite du stockage et sa version SQLite.
- `interface/` : les menus et les saisies.
- `taches/rapport_hebdo.py` : la tâche automatique.
- `main.py` : le menu principal.

## Tests

Il y a 79 tests, à lancer avec `uv run pytest`.
La couverture des classes et des règles de gestion est de 91 % :
`uv run --with pytest-cov pytest --cov=residences.models --cov=residences.services`

## Répartition du travail

- Amoussou O'neile Michelle : relogement, inspections, menu entretien, passage à uv, importation CSV.
- Moussa Daouda Chamsiya : affectation, paiement, statistiques, saisie, menu logement.

## Limites et extensions

- La classe abstraite ne couvre que la création de la base et les résidents.
Le reste utilise directement la connexion SQLite.
- Nous n'avons pas fait le stockage PostgreSQL.
- On ne peut pas supprimer, pour garder l'historique des séjours.
- En plus de la base du sujet, nous avons ajouté le relogement avec historique,
les paiements, les inspections et les renvois.
