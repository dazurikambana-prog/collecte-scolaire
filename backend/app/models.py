"""Modèles SQLAlchemy reflétant docs/schema.sql.

Couvre l'ensemble des sections des fiches EP et EM. La section 1 (identité) est
pleinement exploitée par l'API actuelle ; les autres tables sont prêtes pour les
prochaines sections.
"""
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Circonscription(Base):
    __tablename__ = "circonscriptions"
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(150), unique=True)
    zones: Mapped[list["ZonePedagogique"]] = relationship(back_populates="circonscription")


class ZonePedagogique(Base):
    __tablename__ = "zones_pedagogiques"
    id: Mapped[int] = mapped_column(primary_key=True)
    circonscription_id: Mapped[int] = mapped_column(ForeignKey("circonscriptions.id"))
    nom: Mapped[str] = mapped_column(String(150))
    circonscription: Mapped[Circonscription] = relationship(back_populates="zones")


class UnitePedagogique(Base):
    __tablename__ = "unites_pedagogiques"
    id: Mapped[int] = mapped_column(primary_key=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones_pedagogiques.id"))
    nom: Mapped[str] = mapped_column(String(150))


class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(180), unique=True)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="directeur")
    ecole_id: Mapped[int | None] = mapped_column(ForeignKey("ecoles.id"), nullable=True)
    actif: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Ecole(Base):
    """Section 1 — IDENTIFICATION ET LOCALISATION DE L'ÉCOLE (EP et EM)."""

    __tablename__ = "ecoles"
    id: Mapped[int] = mapped_column(primary_key=True)
    type_ecole: Mapped[str] = mapped_column(String(2))  # EP | EM
    code_etablissement: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    nom: Mapped[str] = mapped_column(String(200))
    annee_creation: Mapped[str | None] = mapped_column(String(4), nullable=True)
    reference_creation: Mapped[str | None] = mapped_column(String(150), nullable=True)
    annee_extension: Mapped[str | None] = mapped_column(String(4), nullable=True)
    reference_extension: Mapped[str | None] = mapped_column(String(150), nullable=True)
    statut: Mapped[str | None] = mapped_column(String(20), nullable=True)
    initiative_communautaire: Mapped[str | None] = mapped_column(String(200), nullable=True)
    circonscription_id: Mapped[int | None] = mapped_column(ForeignKey("circonscriptions.id"), nullable=True)
    zone_pedagogique_id: Mapped[int | None] = mapped_column(ForeignKey("zones_pedagogiques.id"), nullable=True)
    unite_pedagogique_id: Mapped[int | None] = mapped_column(ForeignKey("unites_pedagogiques.id"), nullable=True)
    departement: Mapped[str | None] = mapped_column(String(120), nullable=True)
    commune: Mapped[str | None] = mapped_column(String(120), nullable=True)
    arrondissement: Mapped[str | None] = mapped_column(String(120), nullable=True)
    village_quartier: Mapped[str | None] = mapped_column(String(150), nullable=True)
    boite_postale: Mapped[str | None] = mapped_column(String(80), nullable=True)
    telephone: Mapped[str | None] = mapped_column(String(80), nullable=True)
    email: Mapped[str | None] = mapped_column(String(180), nullable=True)
    adresse_postale: Mapped[str | None] = mapped_column(String(180), nullable=True)
    contact_directeur: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    rapports: Mapped[list["Rapport"]] = relationship(back_populates="ecole", cascade="all, delete-orphan")


class Rapport(Base):
    __tablename__ = "rapports"
    __table_args__ = (UniqueConstraint("ecole_id", "annee_scolaire", name="uq_rapport_ecole_annee"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ecole_id: Mapped[int] = mapped_column(ForeignKey("ecoles.id", ondelete="CASCADE"))
    type_rapport: Mapped[str] = mapped_column(String(2))
    annee_scolaire: Mapped[str] = mapped_column(String(9))
    statut: Mapped[str] = mapped_column(String(15), default="brouillon")
    date_remplissage: Mapped[Date | None] = mapped_column(Date, nullable=True)
    rempli_par_nom: Mapped[str | None] = mapped_column(String(150), nullable=True)
    rempli_par_fonction: Mapped[str | None] = mapped_column(String(150), nullable=True)
    controle_cp_zone_num: Mapped[str | None] = mapped_column(String(50), nullable=True)
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    validated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ecole: Mapped[Ecole] = relationship(back_populates="rapports")
    informations: Mapped["InformationsGenerales | None"] = relationship(
        back_populates="rapport", uselist=False, cascade="all, delete-orphan"
    )


class InformationsGenerales(Base):
    __tablename__ = "informations_generales"
    rapport_id: Mapped[int] = mapped_column(ForeignKey("rapports.id", ondelete="CASCADE"), primary_key=True)
    fondateur_nom: Mapped[str | None] = mapped_column(String(200), nullable=True)
    directeur_nom: Mapped[str | None] = mapped_column(String(200), nullable=True)
    nb_classes_autorisees: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nb_classes_ouvertes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nb_sections_autorisees: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nb_sections_ouvertes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nb_salles_existantes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nb_salles_utilisees: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cantine_dispose: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    cantine_fonctionne: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    cantine_raison_non: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cantine_organisme_soutien: Mapped[str | None] = mapped_column(String(200), nullable=True)
    dispositif_lavage_mains: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    gestion_collegiale: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    gestion_ape: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    gestion_ame: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    gestion_comite_direction: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    gestion_autres: Mapped[str | None] = mapped_column(String(200), nullable=True)

    rapport: Mapped[Rapport] = relationship(back_populates="informations")
