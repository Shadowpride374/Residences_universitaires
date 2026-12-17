pragma foreign_keys = on;

create table Batiment (
    id integer primary key autoincrement,
    nom text not null unique,
    genre text not null check (genre in ('GARCONS', 'FILLES')),
    etat text not null default 'BON_ETAT' check (etat in ('BON_ETAT', 'EN_MAINTENANCE', 'HORS_SERVICE'))
);

create table Studio (
    id integer primary key autoincrement,
    batiment_id integer not null references Batiment(id),
    numero integer not null unique,
    etat text not null default 'BON_ETAT' check (etat in ('BON_ETAT', 'EN_MAINTENANCE', 'HORS_SERVICE'))
);

create table Chambre (
    id integer primary key autoincrement,
    studio_id integer not null references Studio(id),
    numero integer not null check (numero >= 1),
    capacite integer not null check (capacite in (3, 4)),
    etat text not null default 'BON_ETAT' check (etat in ('BON_ETAT', 'EN_MAINTENANCE', 'HORS_SERVICE')),
    unique (studio_id, numero)
);

create table Resident (
    id integer primary key autoincrement,
    matricule text not null unique,
    nom text not null,
    prenom text not null,
    sexe text not null check (sexe in ('M', 'F')),
    date_naissance text,
    lieu_naissance text,
    nationalite text,
    filiere text not null,
    niveau text not null,
    annee_universitaire text,
    etablissement text,
    telephone text not null,
    email text,
    adresse_origine text,
    piece_identite_numero text,
    date_inscription text,
    statut text not null default 'ACTIF' check (statut in ('ACTIF', 'ANCIEN', 'RENVOYE')),
    photo text
);

create table Affectation (
    id integer primary key autoincrement,
    resident_id integer not null references Resident(id),
    chambre_id integer not null references Chambre(id),
    date_entree text not null,
    date_sortie text,
    date_sortie_prevue text,
    motif_fin text check (motif_fin in ('FIN_NORMALE', 'RENVOI', 'RELOGEMENT', 'FERMETURE_SANS_SOLUTION')),
    affectation_suivante_id integer references Affectation(id),
    -- la date de sortie ne précède jamais la date d'entrée
    check (date_sortie is null or date_sortie >= date_entree),
    check (date_sortie_prevue is null or date_sortie_prevue >= date_entree),
    -- date_sortie et motif_fin sont remplis ensemble, ou vides ensemble
    check ((date_sortie is null) = (motif_fin is null))
);

-- un résident ne peut avoir qu'une seule affectation active (sans date de sortie)
create unique index idx_affectation_active on Affectation(resident_id) where date_sortie is null;

create table Paiement (
    id integer primary key autoincrement,
    affectation_id integer not null references Affectation(id),
    date_paiement text not null,
    nb_mois integer not null check (nb_mois >= 1),
    montant integer not null check (montant > 0)
);

create table Remboursement (
    id integer primary key autoincrement,
    affectation_id integer not null references Affectation(id),
    montant integer not null check (montant >= 0),
    date_remboursement text not null,
    motif text not null
);

create table Intervention (
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    studio_id integer references Studio(id),
    chambre_id integer references Chambre(id),
    type text not null,
    description text,
    date_debut text not null,
    date_fin_prevue text,
    date_fin_reelle text,
    statut text not null default 'OUVERTE' check (statut in ('OUVERTE', 'TERMINEE')),
    check (date_fin_prevue is null or date_fin_prevue >= date_debut),
    check (date_fin_reelle is null or date_fin_reelle >= date_debut),
    -- une intervention concerne exactement une cible
    check ((batiment_id is not null) + (studio_id is not null) + (chambre_id is not null) = 1)
);

create table Inspection (
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    studio_id integer references Studio(id),
    chambre_id integer references Chambre(id),
    type text not null check (type in ('ROUTINE', 'ENTREE_SORTIE', 'SECURITE', 'SUIVI')),
    date_inspection text not null,
    inspecteur text not null,
    decision text not null check (decision in ('GARDER_OUVERTE', 'METTRE_EN_MAINTENANCE', 'FERMER')),
    cause text check (cause in ('RESIDENTS', 'INFRASTRUCTURE')),
    observations text,
    -- une inspection concerne exactement une cible
    check ((batiment_id is not null) + (studio_id is not null) + (chambre_id is not null) = 1)
);

create table Inspection_resident (
    inspection_id integer not null references Inspection(id),
    resident_id integer not null references Resident(id),
    primary key (inspection_id, resident_id)
);

create table Renvoi (
    id integer primary key autoincrement,
    resident_id integer not null references Resident(id),
    affectation_id integer not null references Affectation(id),
    inspection_id integer references Inspection(id),
    date_renvoi text not null,
    cause text not null check (cause in ('DEGRADATION', 'COMPORTEMENT', 'IMPAYE', 'NON_RESPECT_REGLEMENT', 'AUTRE')),
    description text,
    decide_par text not null,
    origine text not null check (origine in ('INSPECTION', 'HORS_INSPECTION'))
);