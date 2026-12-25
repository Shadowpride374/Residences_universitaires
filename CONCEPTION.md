# Conception

## Diagramme de classes

```mermaid
classDiagram
    Batiment "1" --> "*" Studio
    Studio "1" --> "*" Chambre
    Chambre "1" --> "*" Affectation
    Resident "1" --> "*" Affectation
    Affectation "1" --> "*" Paiement
    Affectation "1" --> "*" Remboursement
    Resident "1" --> "*" Renvoi
    Stockage <|-- StockageSQLite
```

## Schéma de la base

Le détail des contraintes est dans `src/residences/schema.sql`.

| Table | Liens principaux |
|---|---|
| Batiment | genre et état contrôlés par CHECK |
| Studio, Chambre | Studio → Batiment, Chambre → Studio |
| Resident | matricule unique |
| Affectation | → Resident, Chambre ; une seule active par résident |
| Paiement, Remboursement | → Affectation |
| Intervention, Inspection | une seule cible : bâtiment, studio ou chambre |
| Inspection_resident | → Inspection, Resident |
| Renvoi | → Resident, Affectation, Inspection |

## Principaux choix

1. **Historique des séjours.** Un relogement termine une affectation et en crée une
   nouvelle, reliée à l'ancienne. Les mois payés suivent le résident.
2. **État effectif d'une chambre.** C'est le plus grave entre son état, celui du
   studio et celui du bâtiment.
3. **Transactions.** Les menus entourent les écritures d'un `with conn:` : une règle
   refusée n'enregistre rien.
