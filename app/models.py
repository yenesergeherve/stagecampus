from datetime import date, datetime, timezone
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import UniqueConstraint

class Utilisateur(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True, max_length=100)
    email: str = Field(index=True, unique=True, max_length=255)
    mot_de_passe_hash: str
    role: str = Field(default="etudiant", max_length=20)
    offres: list["Offre"] = Relationship(back_populates="createur")
    candidatures: list["Candidature"] = Relationship(back_populates="etudiant")

class Offre(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    titre: str = Field(index=True, max_length=160)
    entreprise: str = Field(max_length=120)
    ville: str = Field(max_length=100)
    domaine: str = Field(index=True, max_length=100)
    description: str
    type_contrat: str = Field(default="Stage académique", max_length=80)
    date_limite: date
    date_publication: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc)
)
    createur_id: int = Field(foreign_key="utilisateur.id", index=True)
    createur: Optional[Utilisateur] = Relationship(back_populates="offres")
    candidatures: list["Candidature"] = Relationship(back_populates="offre")

class Candidature(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("etudiant_id", "offre_id", name="uq_candidature_etudiant_offre"),)
    id: Optional[int] = Field(default=None, primary_key=True)
    etudiant_id: int = Field(foreign_key="utilisateur.id", index=True)
    offre_id: int = Field(foreign_key="offre.id", index=True)
    date_candidature: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    message: str = Field(default="", max_length=2000)
    statut: str = Field(default="En attente", max_length=30)
    etudiant: Optional[Utilisateur] = Relationship(back_populates="candidatures")
    offre: Optional[Offre] = Relationship(back_populates="candidatures")
