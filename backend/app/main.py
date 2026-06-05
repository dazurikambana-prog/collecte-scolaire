"""API FastAPI de la plateforme de collecte de données scolaires.

Cette première itération expose la section 1 (identité des écoles) et sert le
frontend statique. Les sections suivantes (effectifs, infrastructures,
personnel, export PDF) s'ajouteront sur ce socle.
"""
import os
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Collecte des rapports scolaires — Circonscription Scolaire",
    description="Saisie en ligne des fiches de fin d'année (EP/EM) et tableau de bord.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/ecoles", response_model=schemas.EcoleOut, status_code=201)
def creer_ecole(data: schemas.EcoleCreate, db: Session = Depends(get_db)):
    """Crée/soumet l'identité d'une école (section 1)."""
    return crud.create_ecole(db, data)


@app.get("/api/ecoles", response_model=list[schemas.EcoleOut])
def lister_ecoles(
    type_ecole: Optional[str] = None,
    statut: Optional[str] = None,
    circonscription_id: Optional[int] = None,
    zone_pedagogique_id: Optional[int] = None,
    commune: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Liste filtrable pour le tableau de bord de la circonscription."""
    return crud.list_ecoles(
        db,
        type_ecole=type_ecole,
        statut=statut,
        circonscription_id=circonscription_id,
        zone_pedagogique_id=zone_pedagogique_id,
        commune=commune,
    )


@app.get("/api/ecoles/{ecole_id}", response_model=schemas.EcoleOut)
def obtenir_ecole(ecole_id: int, db: Session = Depends(get_db)):
    ecole = crud.get_ecole(db, ecole_id)
    if not ecole:
        raise HTTPException(status_code=404, detail="École introuvable")
    return ecole


@app.put("/api/ecoles/{ecole_id}", response_model=schemas.EcoleOut)
def modifier_ecole(ecole_id: int, data: schemas.EcoleUpdate, db: Session = Depends(get_db)):
    ecole = crud.get_ecole(db, ecole_id)
    if not ecole:
        raise HTTPException(status_code=404, detail="École introuvable")
    return crud.update_ecole(db, ecole, data)


# --- Service du frontend statique -------------------------------------------
_FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
if os.path.isdir(_FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
