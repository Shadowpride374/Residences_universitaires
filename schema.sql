CREATE TABLE Resident (
    id integer primary key AUTOINCREMENT,
    matricule integer not null unique,
    nom text not null,
    prenom text not null,
    sexe text check( sexe in ("M","F")),
    filiere text not null,
    niveau integer not null check( niveau between 1 and 4),
    telephone text ,
    statut text not null default "Actif" check (statut in ("Actif","Ancien","Renvoyé")),
    nationalite text ,
    annee_universitaire text,
    email text 
);

CREATE TABLE Batiment (
     id integer primary key autoincrement,
     nom text not null,
     genre text not null check(genre in ('F','M')),
     etat text not null check (etat in ('Bon Etat','En Maintenance','Hors service'))
);
    
CREATE TABLE Studio (
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    numero integer not null,
    etat text not null check (etat in ('Bon Etat','En Maintenance','Hors service'))
 
);

CREATE TABLE Chambre (
    id integer primary key autoincrement,
    studio_id integer references Studio(id),
    numero integer not null,
    capacite integer not null check(capacite in (3,4)),
    etat text not null check (etat in ('Bon Etat','En Maintenance','Hors service'))

);

CREATE TABLE Inspection(
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    studio_id integer references Studio(id),
    chambre_id integer references Chambre(id),
    type_ins text not null,
    date_ins text not null,
    decision text check (decision in('ouvert','maintenance','fermé')),
    cause text check (cause in ('résidents','infrastructure')),
    observation text
);

CREATE TABLE Affectation(
    id integer primary key autoincrement,
    resident_id int not null references Resident(id),
    chambre_id int not null references Chambre(id),
    date_entree text,
    date_sortie_prevue text not null,
    date_sortie text,
    motif_fin TEXT CHECK (motif_fin IS NULL OR motif_fin IN
                            ('FIN_NORMALE','RENVOI','RELOGEMENT','FERMETURE_SANS_SOLUTION')),

    affectation_suivante_id INTEGER REFERENCES affectation(id),
    CHECK (date_sortie IS NULL OR date_sortie >= date_entree),
    CHECK (date_sortie_prevue IS NULL OR date_sortie_prevue >= date_entree),
    CHECK ((date_sortie IS NULL) = (motif_fin IS NULL))
    
);

CREATE TABLE Intervention(
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    studio_id integer references Studio(id),
    chambre_id integer references Chambre(id),
    type text,
    description text,
    date_debut text,
    date_fin_prevue text not null,
    date_fin_reelle text,
    statut text default 'en cours' check (statut in ('en cours','terminée')),
    CHECK (date_fin_reelle IS NULL OR date_fin_reelle >= date_debut),
    CHECK (date_fin_prevue IS NULL OR date_fin_prevue >= date_debut)

);

CREATE TABLE inspection_resident (
    inspection_id integer not null references Inspection(id),
    resident_id integer not null references Resident(id),
    primary key (inspection_id, resident_id)

);

CREATE TABLE renvoie (
    id integer primary key autoincrement,
    resident_id integer not null references Resident(id),
    affectation_id integer not null references Affectation(id),
    date text,
    cause text not null,
    description text,
    inspection_id integer references Inspection(id)
);

CREATE TABLE paiement (
    id integer primary key autoincrement,
    affectation_id integer not null references Affectation(id),
    date text,
    nb_mois integer check (nb_mois >= 1),
    montant integer check (montant >= 10000)
);

CREATE TABLE remboursement(
    id integer primary key autoincrement,
    affectation_id integer not null references Affectation(id),
    montant integer check (montant >= 10000),
    date text ,
    motif text
);CREATE TABLE Resident (
    id integer primary key AUTOINCREMENT,
    matricule integer not null unique,
    nom text not null,
    prenom text not null,
    sexe text check( sexe in ("M","F")),
    filiere text not null,
    niveau integer not null check( niveau between 1 and 4),
    telephone text ,
    statut text not null default "Actif" check (statut in ("Actif","Ancien","Renvoyé")),
    nationalite text ,
    annee_universitaire text,
    email text 
);

CREATE TABLE Batiment (
     id integer primary key autoincrement,
     nom text not null,
     genre text not null check(genre in ('F','M')),
     etat text not null check (etat in ('Bon Etat','En Maintenance','Hors service'))
);
    
CREATE TABLE Studio (
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    numero integer not null,
    etat text not null check (etat in ('Bon Etat','En Maintenance','Hors service'))
 
);

CREATE TABLE Chambre (
    id integer primary key autoincrement,
    studio_id integer references Studio(id),
    numero integer not null,
    capacite integer not null check(capacite in (3,4)),
    etat text not null check (etat in ('Bon Etat','En Maintenance','Hors service'))

);

CREATE TABLE Inspection(
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    studio_id integer references Studio(id),
    chambre_id integer references Chambre(id),
    type_ins text not null,
    date_ins text not null,
    decision text check (decision in('ouvert','maintenance','fermé')),
    cause text check (cause in ('résidents','infrastructure')),
    observation text
);

CREATE TABLE Affectation(
    id integer primary key autoincrement,
    resident_id int not null references Resident(id),
    chambre_id int not null references Chambre(id),
    date_entree text,
    date_sortie_prevue text not null,
    date_sortie text,
    motif_fin TEXT CHECK (motif_fin IS NULL OR motif_fin IN
                            ('FIN_NORMALE','RENVOI','RELOGEMENT','FERMETURE_SANS_SOLUTION')),

    affectation_suivante_id INTEGER REFERENCES affectation(id),
    CHECK (date_sortie IS NULL OR date_sortie >= date_entree),
    CHECK (date_sortie_prevue IS NULL OR date_sortie_prevue >= date_entree),
    CHECK ((date_sortie IS NULL) = (motif_fin IS NULL))
    
);

CREATE TABLE Intervention(
    id integer primary key autoincrement,
    batiment_id integer references Batiment(id),
    studio_id integer references Studio(id),
    chambre_id integer references Chambre(id),
    type text,
    description text,
    date_debut text,
    date_fin_prevue text not null,
    date_fin_reelle text,
    statut text default 'en cours' check (statut in ('en cours','terminée')),
    CHECK (date_fin_reelle IS NULL OR date_fin_reelle >= date_debut),
    CHECK (date_fin_prevue IS NULL OR date_fin_prevue >= date_debut)

);

CREATE TABLE inspection_resident (
    inspection_id integer not null references Inspection(id),
    resident_id integer not null references Resident(id),
    primary key (inspection_id, resident_id)

);

CREATE TABLE renvoie (
    id integer primary key autoincrement,
    resident_id integer not null references Resident(id),
    affectation_id integer not null references Affectation(id),
    date text,
    cause text not null,
    description text,
    inspection_id integer references Inspection(id)
);

CREATE TABLE paiement (
    id integer primary key autoincrement,
    affectation_id integer not null references Affectation(id),
    date text,
    nb_mois integer check (nb_mois >= 1),
    montant integer check (montant >= 10000)
);

CREATE TABLE remboursement(
    id integer primary key autoincrement,
    affectation_id integer not null references Affectation(id),
    montant integer check (montant >= 10000),
    date text ,
    motif text
);