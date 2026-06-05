"""Schémas Pydantic (validation entrée/sortie de l'API)."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

TypeEcole = Literal["EP", "EM"]
StatutEcole = Literal["Public", "Privé", "Communautaire"]


class EcoleBase(BaseModel):
    """Section 1 — IDENTIFICATION ET LOCALISATION DE L'ÉCOLE."""

    type_ecole: TypeEcole
    nom: str = Field(..., min_length=1, max_length=200)
    code_etablissement: Optional[str] = None
    annee_creation: Optional[str] = Field(default=None, max_length=4)
    reference_creation: Optional[str] = None
    annee_extension: Optional[str] = Field(default=None, max_length=4)
    reference_extension: Optional[str] = None
    statut: Optional[StatutEcole] = None
    initiative_communautaire: Optional[str] = None
    # Réseau d'animation pédagogique
    circonscription_id: Optional[int] = None
    zone_pedagogique_id: Optional[int] = None
    unite_pedagogique_id: Optional[int] = None
    # Administration territoriale
    departement: Optional[str] = None
    commune: Optional[str] = None
    arrondissement: Optional[str] = None
    village_quartier: Optional[str] = None
    # Adresse (EP)
    boite_postale: Optional[str] = None
    telephone: Optional[str] = None
    email: Optional[EmailStr] = None
    # Adresse (EM)
    adresse_postale: Optional[str] = None
    contact_directeur: Optional[str] = None


class EcoleCreate(EcoleBase):
    pass


class EcoleUpdate(EcoleBase):
    type_ecole: Optional[TypeEcole] = None
    nom: Optional[str] = None


class EcoleOut(EcoleBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime
