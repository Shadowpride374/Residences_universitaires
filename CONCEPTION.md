# Conception

## Diagramme de classes

```mermaid
classDiagram
    class Batiment {
        nom
        genre
        etat
    }
    class Studio {
        numero
        etat
    }
    class Chambre {
        numero
        capacite
        etat
    }
    class Resident {
        matricule
        nom
        prenom
        sexe
        statut
    }
    class Affectation {
        date_entree
        date_sortie
        date_sortie_prevue
        motif_fin
    }
    class Paiement {
        date_paiement
        nb_mois
        montant
    }
    class Remboursement {
        date_remboursement
        montant
        motif
    }
    class Inspection {
        date_inspection
        inspecteur
        decision
        cause
    }
    class Intervention {
        type
        date_debut
        date_fin_prevue
        statut
    }
    class Renvoi {
        date_renvoi
        cause
        decide_par
    }
    class Stockage {
        <<abstract>>
    }

    Batiment "1" --> "*" Studio
    Studio "1" --> "*" Chambre
    Chambre "1" --> "*" Affectation
    Resident "1" --> "*" Affectation
    Affectation "1" --> "*" Paiement
    Affectation "1" --> "*" Remboursement
    Resident "1" --> "*" Renvoi
    Affectation "1" --> "*" Renvoi
    Inspection "0..1" --> "*" Renvoi
    Inspection "*" --> "*" Resident
    Batiment "0..1" --> "*" Inspection
    Studio "0..1" --> "*" Inspection
    Chambre "0..1" --> "*" Inspection
    Batiment "0..1" --> "*" Intervention
    Studio "0..1" --> "*" Intervention
    Chambre "0..1" --> "*" Intervention
    Stockage <|-- StockageSQLite
```

## Schéma de la base

Toutes les contraintes sont dans `src/residences/schema.sql`.

| Table | Liens et contraintes principales |
|---|---|
| Batiment | nom unique, genre et état vérifiés par CHECK |
| Studio | lié à un bâtiment, numéro unique |
| Chambre | liée à un studio, capacité de 3 ou 4 |
| Resident | matricule unique |
| Affectation | liée à un résident et une chambre, une seule en cours par résident |
| Paiement, Remboursement | liés à une affectation |
| Inspection, Intervention | portent sur un bâtiment, un studio ou une chambre |
| Inspection_resident | relie une inspection aux résidents concernés |
| Renvoi | lié à un résident, une affectation et parfois une inspection |

## Principaux choix

1. **Garder l'historique des séjours.** Quand on reloge un résident, on termine
   son affectation et on en crée une nouvelle, reliée à l'ancienne.
   Les mois déjà payés le suivent.
2. **État d'une chambre.** On prend le plus grave entre l'état de la chambre,
   celui du studio et celui du bâtiment.
3. **Transactions.** Les écritures sont faites dans un `with conn:`. Si une règle
   est refusée, rien n'est enregistré.
