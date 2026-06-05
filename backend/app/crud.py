"""Opérations base de données pour la section 1 (identité des écoles)."""
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


def create_ecole(db: Session, data: schemas.EcoleCreate) -> models.Ecole:
    ecole = models.Ecole(**data.model_dump(exclude_none=False))
    db.add(ecole)
    db.commit()
    db.refresh(ecole)
    return ecole


def get_ecole(db: Session, ecole_id: int) -> Optional[models.Ecole]:
    return db.get(models.Ecole, ecole_id)


def update_ecole(db: Session, ecole: models.Ecole, data: schemas.EcoleUpdate) -> models.Ecole:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(ecole, key, value)
    db.commit()
    db.refresh(ecole)
    return ecole


def list_ecoles(
    db: Session,
    type_ecole: Optional[str] = None,
    statut: Optional[str] = None,
    circonscription_id: Optional[int] = None,
    zone_pedagogique_id: Optional[int] = None,
    commune: Optional[str] = None,
) -> list[models.Ecole]:
    """Liste filtrable (filtres du tableau de bord de la circonscription)."""
    stmt = select(models.Ecole)
    if type_ecole:
        stmt = stmt.where(models.Ecole.type_ecole == type_ecole)
    if statut:
        stmt = stmt.where(models.Ecole.statut == statut)
    if circonscription_id:
        stmt = stmt.where(models.Ecole.circonscription_id == circonscription_id)
    if zone_pedagogique_id:
        stmt = stmt.where(models.Ecole.zone_pedagogique_id == zone_pedagogique_id)
    if commune:
        stmt = stmt.where(models.Ecole.commune.ilike(f"%{commune}%"))
    stmt = stmt.order_by(models.Ecole.created_at.desc())
    return list(db.execute(stmt).scalars().all())
