-- =============================================================================
-- Plateforme de collecte de données scolaires - Schéma de base de données
-- Cible : PostgreSQL 15+  (notes SQLite en commentaire)
-- Encodage : UTF-8
-- =============================================================================

-- ---- Types énumérés -------------------------------------------------------
-- (Sous SQLite, remplacer les ENUM par TEXT + CHECK(...).)
CREATE TYPE type_ecole_enum        AS ENUM ('EP', 'EM');
CREATE TYPE statut_ecole_enum      AS ENUM ('Public', 'Privé', 'Communautaire');
CREATE TYPE role_enum              AS ENUM ('directeur', 'circonscription', 'admin');
CREATE TYPE statut_rapport_enum    AS ENUM ('brouillon', 'soumis', 'valide', 'rejete');
CREATE TYPE organisation_enum      AS ENUM ('Simple', 'Jumelée', 'Multigrade');
CREATE TYPE categorie_effectif_enum AS ENUM
    ('debut_annee', 'fin_annee', 'promus', 'redoublants', 'abandons', 'besoin_specifique');
CREATE TYPE sexe_eleve_enum        AS ENUM ('G', 'F');
CREATE TYPE sexe_perso_enum        AS ENUM ('M', 'F');
CREATE TYPE type_local_enum        AS ENUM ('salle_classe', 'bureau_magasin');
CREATE TYPE categorie_equip_enum   AS ENUM ('materiel_pedagogique', 'exterieur', 'interieur');

-- ---- Référentiel du réseau d'animation pédagogique ------------------------
CREATE TABLE circonscriptions (
    id          SERIAL PRIMARY KEY,
    nom         VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE zones_pedagogiques (
    id                  SERIAL PRIMARY KEY,
    circonscription_id  INTEGER NOT NULL REFERENCES circonscriptions(id),
    nom                 VARCHAR(150) NOT NULL
);

CREATE TABLE unites_pedagogiques (
    id          SERIAL PRIMARY KEY,
    zone_id     INTEGER NOT NULL REFERENCES zones_pedagogiques(id),
    nom         VARCHAR(150) NOT NULL
);

-- ---- Sécurité / comptes ---------------------------------------------------
CREATE TABLE utilisateurs (
    id                SERIAL PRIMARY KEY,
    email             VARCHAR(180) NOT NULL UNIQUE,
    mot_de_passe_hash VARCHAR(255) NOT NULL,
    role              role_enum NOT NULL DEFAULT 'directeur',
    ecole_id          INTEGER,                       -- FK ajoutée après ecoles
    actif             BOOLEAN NOT NULL DEFAULT TRUE,
    created_at        TIMESTAMP NOT NULL DEFAULT now()
);

-- ---- Section 1 : identité de l'école -------------------------------------
CREATE TABLE ecoles (
    id                        SERIAL PRIMARY KEY,
    type_ecole                type_ecole_enum NOT NULL,
    code_etablissement        VARCHAR(50) UNIQUE,
    nom                       VARCHAR(200) NOT NULL,
    annee_creation            VARCHAR(4),
    reference_creation        VARCHAR(150),
    annee_extension           VARCHAR(4),
    reference_extension       VARCHAR(150),
    statut                    statut_ecole_enum,
    initiative_communautaire  VARCHAR(200),
    circonscription_id        INTEGER REFERENCES circonscriptions(id),
    zone_pedagogique_id       INTEGER REFERENCES zones_pedagogiques(id),
    unite_pedagogique_id      INTEGER REFERENCES unites_pedagogiques(id),
    departement               VARCHAR(120),
    commune                   VARCHAR(120),
    arrondissement            VARCHAR(120),
    village_quartier          VARCHAR(150),
    boite_postale             VARCHAR(80),   -- EP
    telephone                 VARCHAR(80),   -- EP
    email                     VARCHAR(180),  -- EP
    adresse_postale           VARCHAR(180),  -- EM
    contact_directeur         VARCHAR(120),  -- EM
    created_at                TIMESTAMP NOT NULL DEFAULT now(),
    updated_at                TIMESTAMP NOT NULL DEFAULT now()
);

ALTER TABLE utilisateurs
    ADD CONSTRAINT fk_utilisateur_ecole FOREIGN KEY (ecole_id) REFERENCES ecoles(id);

CREATE INDEX idx_ecoles_filtres
    ON ecoles (type_ecole, statut, circonscription_id, zone_pedagogique_id);

-- ---- Rapport (soumission annuelle) ---------------------------------------
CREATE TABLE rapports (
    id                    SERIAL PRIMARY KEY,
    ecole_id              INTEGER NOT NULL REFERENCES ecoles(id) ON DELETE CASCADE,
    type_rapport          type_ecole_enum NOT NULL,
    annee_scolaire        VARCHAR(9) NOT NULL,        -- ex. '2024-2025'
    statut                statut_rapport_enum NOT NULL DEFAULT 'brouillon',
    date_remplissage      DATE,
    rempli_par_nom        VARCHAR(150),
    rempli_par_fonction   VARCHAR(150),
    controle_cp_zone_num  VARCHAR(50),
    observations          TEXT,
    submitted_at          TIMESTAMP,
    validated_at          TIMESTAMP,
    created_at            TIMESTAMP NOT NULL DEFAULT now(),
    updated_at            TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT uq_rapport_ecole_annee UNIQUE (ecole_id, annee_scolaire)
);

CREATE INDEX idx_rapports_suivi ON rapports (annee_scolaire, statut, type_rapport);

-- ---- Section 2 : informations générales (1-1) ----------------------------
CREATE TABLE informations_generales (
    rapport_id                  INTEGER PRIMARY KEY REFERENCES rapports(id) ON DELETE CASCADE,
    fondateur_nom               VARCHAR(200),
    directeur_nom               VARCHAR(200),
    nb_classes_autorisees       INTEGER,   -- EP
    nb_classes_ouvertes         INTEGER,   -- EP
    nb_sections_autorisees      INTEGER,   -- EM
    nb_sections_ouvertes        INTEGER,   -- EM
    nb_salles_existantes        INTEGER,
    nb_salles_utilisees         INTEGER,
    cantine_dispose             BOOLEAN,
    cantine_fonctionne          BOOLEAN,   -- EP
    cantine_raison_non          VARCHAR(255),
    cantine_organisme_soutien   VARCHAR(200), -- EM
    dispositif_lavage_mains     BOOLEAN,   -- EM
    gestion_collegiale          BOOLEAN,   -- EM
    gestion_ape                 BOOLEAN,
    gestion_ame                 BOOLEAN,
    gestion_comite_direction    BOOLEAN,
    gestion_autres              VARCHAR(200)
);

-- ---- Structure pédagogique (EP 2.4 / EM IV) ------------------------------
CREATE TABLE structure_pedagogique (
    id                  SERIAL PRIMARY KEY,
    rapport_id          INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    type_organisation   organisation_enum NOT NULL,
    niveau              VARCHAR(20) NOT NULL,  -- CI..CM2 / PETITS / GRANDS / SALLES_*
    valeur              INTEGER NOT NULL DEFAULT 0,
    UNIQUE (rapport_id, type_organisation, niveau)
);

-- ---- Effectifs des élèves (EP 3 / EM III) --------------------------------
CREATE TABLE effectifs (
    id          SERIAL PRIMARY KEY,
    rapport_id  INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    categorie   categorie_effectif_enum NOT NULL,
    niveau      VARCHAR(10) NOT NULL,    -- CI..CM2 / PETITS / GRANDS
    sexe        sexe_eleve_enum NOT NULL,
    effectif    INTEGER NOT NULL DEFAULT 0,
    UNIQUE (rapport_id, categorie, niveau, sexe)
);

-- ---- Infrastructures (EP 4 / EM VI) --------------------------------------
CREATE TABLE infrastructures (
    id                      SERIAL PRIMARY KEY,
    rapport_id              INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    type_local              type_local_enum NOT NULL,
    materiaux_definitifs    INTEGER NOT NULL DEFAULT 0,  -- (a)
    materiaux_provisoires   INTEGER NOT NULL DEFAULT 0,  -- (b)
    sans_mur_toit           INTEGER NOT NULL DEFAULT 0,
    en_construction         INTEGER NOT NULL DEFAULT 0,  -- EM
    UNIQUE (rapport_id, type_local)
    -- total (a+b) calculé à l'affichage / requête
);

-- ---- Mobilier (EP 5 / EM VII) --------------------------------------------
CREATE TABLE mobilier (
    id              SERIAL PRIMARY KEY,
    rapport_id      INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    type_mobilier   VARCHAR(50) NOT NULL,
    niveau          VARCHAR(10),   -- EP : CI..CM2 ; EM : NULL
    quantite        INTEGER NOT NULL DEFAULT 0
);

-- ---- Manuels (EP 6) ------------------------------------------------------
CREATE TABLE manuels (
    id          SERIAL PRIMARY KEY,
    rapport_id  INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    type_manuel VARCHAR(30) NOT NULL,   -- francais / maths
    niveau      VARCHAR(10) NOT NULL,   -- CI..CM2
    quantite    INTEGER NOT NULL DEFAULT 0
);

-- ---- Équipements / matériel (EM V, VIII, IX) -----------------------------
CREATE TABLE equipements (
    id                SERIAL PRIMARY KEY,
    rapport_id        INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    categorie         categorie_equip_enum NOT NULL,
    type_equipement   VARCHAR(80) NOT NULL,
    quantite          INTEGER NOT NULL DEFAULT 0,
    autres_precision  VARCHAR(200)
);

-- ---- Structures de gestion / fonctionnement (EP 7 / EM X) ----------------
CREATE TABLE structures_gestion (
    id           SERIAL PRIMARY KEY,
    rapport_id   INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    type_reunion VARCHAR(40) NOT NULL,  -- assemblee_generale, reunion_ape, reunion_ame, conseil_maitres
    nombre       INTEGER NOT NULL DEFAULT 0
);

-- ---- Personnel enseignant (EP 7 / EM XI) ---------------------------------
CREATE TABLE personnel_enseignant (
    id                            SERIAL PRIMARY KEY,
    rapport_id                    INTEGER NOT NULL REFERENCES rapports(id) ON DELETE CASCADE,
    numero_ordre                  INTEGER,
    numero_matricule              VARCHAR(40),
    nom_prenoms                   VARCHAR(200),
    sexe                          sexe_perso_enum,
    annee_naissance               VARCHAR(4),
    diplome_academique            VARCHAR(60),
    diplome_professionnel         VARCHAR(60),
    grade                         VARCHAR(60),
    statut                        VARCHAR(40),   -- FE, ACE, CNR, Stagiaire, Suppléant, PRIVE, Autre
    fonction                      VARCHAR(40),   -- Directeur / Adjoint
    qualite                       VARCHAR(40),   -- EM : Instituteur / Éducateur
    cours_tenu                    VARCHAR(20),   -- EP : classe ; EM : section
    indice_reel                   INTEGER,
    anciennete_fonction_publique  INTEGER,
    anciennete_departement        INTEGER,
    anciennete_ecole              INTEGER,
    date_derniere_formation       DATE,          -- EP
    nb_visites_inspecteur         INTEGER,
    nb_visites_cp                 INTEGER,
    nb_visites_directeur          INTEGER,
    pourcentage_participation_up  INTEGER
);

-- =============================================================================
-- Vues d'agrégation pour le tableau de bord
-- =============================================================================
CREATE VIEW v_effectifs_totaux AS
SELECT rapport_id, categorie, niveau,
       SUM(CASE WHEN sexe = 'G' THEN effectif ELSE 0 END) AS garcons,
       SUM(CASE WHEN sexe = 'F' THEN effectif ELSE 0 END) AS filles,
       SUM(effectif)                                       AS total
FROM effectifs
GROUP BY rapport_id, categorie, niveau;
