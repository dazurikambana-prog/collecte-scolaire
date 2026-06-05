# Architecture de la base de données — Plateforme de collecte de données scolaires

Plateforme de collecte des **Rapports de fin d'année** des écoles d'une
Circonscription Scolaire (République du Bénin — MEMP), pour les écoles
**primaires (EP)** et **maternelles (EM)**.

## 1. Choix technologiques recommandés

| Couche | Recommandation | Justification |
|--------|----------------|---------------|
| SGBD (production) | **PostgreSQL 15+** | Intégrité référentielle, types `ENUM`, agrégations rapides pour les statistiques, contraintes d'unicité. |
| SGBD (développement) | **SQLite** | Zéro configuration ; le code (SQLAlchemy) est portable Postgres ↔ SQLite. |
| Backend / API | **FastAPI + SQLAlchemy** | API REST typée, validation Pydantic, documentation OpenAPI automatique. |
| Temps réel (tableau de bord) | Rafraîchissement par *polling* léger au démarrage, **WebSocket** en évolution. | Simplicité d'abord, montée en charge ensuite. |
| Export PDF | Gabarit HTML identique au formulaire → **WeasyPrint** (serveur) ou impression navigateur (`@media print`). | Réutilise exactement la mise en page et l'en-tête officiel → rendu « au millimètre près ». |

> L'en-tête officiel (armoiries + drapeau + MINISTÈRE DES ENSEIGNEMENTS
> MATERNEL ET PRIMAIRE + coordonnées) est extrait tel quel des PDF d'origine
> (`frontend/assets/img/header-officiel.jpg`) et réutilisé à l'identique dans
> les formulaires **et** les exports PDF.

## 2. Vue d'ensemble du modèle

```
circonscriptions ──< zones_pedagogiques ──< unites_pedagogiques
        │
        └──< ecoles ──< rapports ──┬── informations_generales (1-1)
                                   ├── structure_pedagogique (n)
                                   ├── effectifs (n)
                                   ├── infrastructures (n)
                                   ├── mobilier (n)
                                   ├── manuels (n)
                                   ├── equipements (n)        (surtout EM)
                                   ├── structures_gestion (n)
                                   └── personnel_enseignant (n)

utilisateurs ──> (role: directeur | circonscription | admin), lié à une ecole
```

**Principe clé** : l'**identité** de l'école (section 1) est stable et vit dans
`ecoles`. Chaque **soumission annuelle** est un `rapport` (un par école et par
année scolaire) auquel se rattachent toutes les sections de données. Cela permet
le suivi pluriannuel et les filtres du tableau de bord (par école, secteur,
statut, zone, année…).

## 3. Tables de référence et sécurité

### `circonscriptions`, `zones_pedagogiques`, `unites_pedagogiques`
Réseau d'animation pédagogique (hiérarchie). Utilisées pour les filtres et la
cohérence des saisies.

### `utilisateurs`
Espace d'administration sécurisé.
| Colonne | Type | Notes |
|--------|------|------|
| id | PK | |
| email | varchar unique | identifiant de connexion |
| mot_de_passe_hash | varchar | bcrypt/argon2 |
| role | enum(`directeur`,`circonscription`,`admin`) | autorisations |
| ecole_id | FK → ecoles (nullable) | renseigné pour un directeur |
| actif | bool | |
| created_at | timestamp | |

- **directeur** : remplit/soumet le rapport de SON école.
- **circonscription** : consulte le tableau de bord, filtre, exporte, valide.
- **admin** : gestion des comptes et des référentiels.

## 4. Identité de l'école

### `ecoles` (section 1 — IDENTIFICATION ET LOCALISATION)
Superset couvrant EP et EM (les libellés diffèrent, les champs se recouvrent).

| Colonne | Type | EP | EM | Champ source |
|--------|------|----|----|--------------|
| id | PK | | | |
| type_ecole | enum(`EP`,`EM`) | ✓ | ✓ | type de fiche |
| code_etablissement | varchar unique (null) | ✓ | ✓ | identifiant interne |
| nom | varchar | ✓ | ✓ | 1.1 |
| annee_creation | varchar(4) | ✓ | ✓ | 1.2 |
| reference_creation | varchar | ✓ | ✓ | 1.2 |
| annee_extension | varchar(4) | ✓ | ✓ | 1.3 |
| reference_extension | varchar | ✓ | ✓ | 1.3 |
| statut | enum(`Public`,`Privé`,`Communautaire`) | ✓ | ✓ | 1.4 |
| initiative_communautaire | varchar | ✓ | ✓ | 1.4 |
| circonscription_id | FK | ✓ | ✓ | EP 1.5-i / EM 1.8 |
| zone_pedagogique_id | FK | ✓ | ✓ | EP 1.5-ii / EM 1.9 |
| unite_pedagogique_id | FK | ✓ | ✓ | EP 1.5-iii / EM 1.10 |
| departement | varchar | ✓ | ✓ | EP 1.6-i / EM 1.5 |
| commune | varchar | ✓ | ✓ | EP 1.6-ii / EM 1.6 |
| arrondissement | varchar | ✓ | ✓ | EP 1.6-iii / EM 1.7 |
| village_quartier | varchar | ✓ | ✓ | EP 1.6-iv / EM 1.11 |
| boite_postale | varchar | ✓ | – | EP 1.8 |
| telephone | varchar | ✓ | – | EP 1.8 |
| email | varchar | ✓ | – | EP E-mail |
| adresse_postale | varchar | – | ✓ | EM 1.12 |
| contact_directeur | varchar | – | ✓ | EM 1.13 |
| created_at / updated_at | timestamp | | | |

> Note : l'EM nomme le statut communautaire « Centre Préscolaire
> Communautaire » ; il est stocké sous la valeur `Communautaire` avec le libellé
> d'affichage géré côté formulaire.

## 5. Le rapport (soumission annuelle)

### `rapports`
| Colonne | Type | Notes |
|--------|------|------|
| id | PK | |
| ecole_id | FK → ecoles | |
| type_rapport | enum(`EP`,`EM`) | redondant avec ecole pour requêtes rapides |
| annee_scolaire | varchar(9) | ex. `2024-2025` |
| statut | enum(`brouillon`,`soumis`,`valide`,`rejete`) | suivi temps réel |
| date_remplissage | date | bas de page |
| rempli_par_nom | varchar | |
| rempli_par_fonction | varchar | |
| controle_cp_zone_num | varchar | « Conseiller Pédagogique de Zone n° » |
| observations | text | |
| submitted_at / validated_at | timestamp | |
| created_at / updated_at | timestamp | |

**Contrainte** : `UNIQUE(ecole_id, annee_scolaire)` — un seul rapport par école et par an.

### `informations_generales` (section 2 / II — 1-1 avec `rapports`)
| Colonne | Type | EP | EM |
|--------|------|----|----|
| rapport_id | FK unique | ✓ | ✓ |
| fondateur_nom | varchar | ✓ | ✓ |
| directeur_nom | varchar | ✓ | ✓ |
| nb_classes_autorisees | int | ✓ | – |
| nb_classes_ouvertes | int | ✓ | – |
| nb_sections_autorisees | int | – | ✓ |
| nb_sections_ouvertes | int | – | ✓ |
| nb_salles_existantes | int | ✓ | ✓ |
| nb_salles_utilisees | int | ✓ | ✓ |
| cantine_dispose | bool | ✓ | ✓ |
| cantine_fonctionne | bool | ✓ | – |
| cantine_raison_non | varchar | ✓ | – |
| cantine_organisme_soutien | varchar | – | ✓ |
| dispositif_lavage_mains | bool | – | ✓ |
| gestion_collegiale | bool | – | ✓ |
| gestion_ape / gestion_ame / gestion_comite_direction | bool | – | ✓ |
| gestion_autres | varchar | – | ✓ |

## 6. Données chiffrées (tables génériques, normalisées)

Le choix de tables **génériques (clé/valeur normalisée)** plutôt que de très
larges tables à dizaines de colonnes facilite : (a) la mutualisation EP/EM,
(b) les agrégations du tableau de bord, (c) l'évolution du formulaire.

### `structure_pedagogique` (EP 2.4 / EM IV)
| Colonne | Type | Valeurs |
|--------|------|---------|
| rapport_id | FK | |
| type_organisation | enum | `Simple`,`Jumelée`,`Multigrade` |
| niveau | enum | EP: `CI`,`CP`,`CE1`,`CE2`,`CM1`,`CM2`,`SALLES_UTILISEES` · EM: `PETITS`,`GRANDS`,`SALLES_CLASSE` |
| valeur | int | |

### `effectifs` (EP 3 / EM III) — cœur statistique
| Colonne | Type | Valeurs |
|--------|------|---------|
| rapport_id | FK | |
| categorie | enum | `debut_annee`,`fin_annee`,`promus`,`redoublants`,`abandons`,`besoin_specifique` |
| niveau | enum | EP: `CI`…`CM2` · EM: `PETITS`,`GRANDS` |
| sexe | enum | `G`,`F` |
| effectif | int | |

`UNIQUE(rapport_id, categorie, niveau, sexe)`.
Les **Totaux** par niveau (`T = G+F`), par **ENSEMBLE** (somme des niveaux) et le
**Total école** (EM) sont **calculés** (vues SQL / API), jamais stockés, pour
éviter toute incohérence. Les mêmes calculs sont effectués en direct côté
JavaScript pendant la saisie.

### `infrastructures` (EP 4 / EM VI)
| Colonne | Type | Notes |
|--------|------|------|
| rapport_id | FK | |
| type_local | enum(`salle_classe`,`bureau_magasin`) | |
| materiaux_definitifs | int | (a) |
| materiaux_provisoires | int | (b) |
| sans_mur_toit | int | |
| en_construction | int | EM uniquement |
| total | int (calculé a+b) | |

### `mobilier` (EP 5 / EM VII)
| Colonne | Type | Notes |
|--------|------|------|
| rapport_id | FK | |
| type_mobilier | varchar | EP : `table_chaise`, `table_banc_2`, `table_banc_3plus`, `bureau_maitre`. EM : `bureaux_enseignants`, `chaises_enseignants`, `armoires`, `tables_jeux`, `tablettes`, `chaises_enfants`, `tables_enfants`, `nattes`, `autres` |
| niveau | enum (null) | EP : par classe (`CI`…`CM2`) · EM : `NULL` (total) |
| quantite | int | |

### `manuels` (EP 6)
| rapport_id | FK |
| type_manuel | varchar (`francais`,`maths`) |
| niveau | enum (`CI`…`CM2`) |
| quantite | int |

### `equipements` (EM V matériel pédagogique, VIII extérieurs, IX intérieurs)
| rapport_id | FK |
| categorie | enum(`materiel_pedagogique`,`exterieur`,`interieur`) |
| type_equipement | varchar |
| quantite | int |
| autres_precision | varchar |

### `structures_gestion` (EP 7 / EM X — fonctionnement)
| rapport_id | FK |
| type_reunion | varchar (`assemblee_generale`,`reunion_ape`,`reunion_ame`,`conseil_maitres`) |
| nombre | int |

## 7. Personnel enseignant (EP 7 / EM XI)

### `personnel_enseignant`
| Colonne | Type | EP | EM |
|--------|------|----|----|
| id | PK | | |
| rapport_id | FK | ✓ | ✓ |
| numero_ordre | int | ✓ | ✓ |
| numero_matricule | varchar | ✓ | ✓ |
| nom_prenoms | varchar | ✓ | ✓ |
| sexe | enum(`M`,`F`) | ✓ | ✓ |
| annee_naissance | varchar(4) | ✓ | ✓ |
| diplome_academique | varchar | ✓ | ✓ |
| diplome_professionnel | varchar | ✓ | ✓ |
| grade | varchar | ✓ | ✓ |
| statut | varchar | ✓ | ✓ | FE, ACE, CNR, Stagiaire, Suppléant, PRIVE, Autre |
| fonction | varchar | ✓ | ✓ | Directeur / Adjoint |
| qualite | varchar | – | ✓ | Instituteur / Éducateur |
| cours_tenu | varchar | ✓ | ✓ | EP : classe · EM : section |
| indice_reel | int | ✓ | ✓ |
| anciennete_fonction_publique | int | ✓ | ✓ |
| anciennete_departement | int | ✓ | ✓ |
| anciennete_ecole | int | ✓ | ✓ |
| date_derniere_formation | date | ✓ | – |
| nb_visites_inspecteur | int | ✓ | ✓ |
| nb_visites_cp | int | ✓ | ✓ |
| nb_visites_directeur | int | ✓ | ✓ |
| pourcentage_participation_up | int | ✓ | ✓ |

## 8. Index et performances (tableau de bord)
- `ecoles(type_ecole, statut, circonscription_id, zone_pedagogique_id)` — filtres.
- `rapports(annee_scolaire, statut, type_rapport)` — suivi temps réel.
- `effectifs(rapport_id, categorie, niveau, sexe)` — agrégats.
- Vues : `v_effectifs_totaux`, `v_statistiques_circonscription` pour les KPI.

## 9. Génération PDF « au millimètre près »
Le PDF n'est **pas** une table : il est généré à la demande à partir des données
du `rapport` via un gabarit HTML/CSS identique au formulaire (mêmes tableaux,
même en-tête officiel, mêmes zones de signature), rendu en PDF. Voir
`backend/app/pdf_export.py` (point d'extension).
