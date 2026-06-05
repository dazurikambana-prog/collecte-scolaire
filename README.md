# Plateforme de collecte de données scolaires — Circonscription Scolaire

Saisie en ligne des **Rapports / Fiches de fin d'année** des écoles **primaires
(EP)** et **maternelles (EM)** (République du Bénin — MEMP), avec tableau de bord
centralisé pour la Circonscription Scolaire et export PDF identique aux documents
officiels.

> **État** : première itération. La **section 1 — Identification et localisation
> de l'école** est entièrement implémentée (EP + EM), fidèle aux documents
> d'origine, avec enregistrement en base et tableau de bord filtrable. Les
> sections suivantes (effectifs, infrastructures, mobilier, manuels, personnel)
> et l'export PDF s'appuieront sur ce socle.

## Structure

```
collecte-scolaire/
├── backend/            API FastAPI + SQLAlchemy (SQLite en dev, PostgreSQL en prod)
│   └── app/
│       ├── main.py         routes API + service du frontend
│       ├── models.py       modèles (toutes sections)
│       ├── schemas.py      validation Pydantic (section 1)
│       ├── crud.py         accès données
│       ├── database.py     connexion
│       └── pdf_export.py   point d'extension export PDF
├── frontend/           HTML / CSS / JS (vanilla)
│   ├── index.html          accueil (EP / EM / tableau de bord)
│   ├── ep.html / em.html   formulaires section 1
│   ├── dashboard.html      tableau de bord filtrable
│   └── assets/
│       ├── css/officiel.css    style fidèle aux fiches officielles
│       ├── js/                 api.js, calculations.js, ep.js, em.js
│       └── img/header-officiel.jpg  en-tête officiel (extrait des PDF)
└── docs/
    ├── architecture-bdd.md     architecture de la base de données
    └── schema.sql              schéma SQL (PostgreSQL)
```

## Démarrage (développement)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Puis ouvrir <http://localhost:8000/> (le backend sert aussi le frontend).
Documentation interactive de l'API : <http://localhost:8000/docs>.

## API (section 1)

| Méthode | Route | Description |
|--------|-------|-------------|
| POST | `/api/ecoles` | Crée/soumet l'identité d'une école |
| GET | `/api/ecoles` | Liste filtrable (`type_ecole`, `statut`, `commune`, …) |
| GET | `/api/ecoles/{id}` | Détail d'une école |
| PUT | `/api/ecoles/{id}` | Mise à jour |

## Base de données

Voir [`docs/architecture-bdd.md`](docs/architecture-bdd.md) et
[`docs/schema.sql`](docs/schema.sql).
