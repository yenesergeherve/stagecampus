from datetime import date
from pydantic import BaseModel, ConfigDict, Field as PydanticField, EmailStr

class OffreCreate(BaseModel):
    titre: str = PydanticField(min_length=4, max_length=160)
    entreprise: str = PydanticField(min_length=2, max_length=120)
    ville: str = PydanticField(min_length=2, max_length=100)
    domaine: str = PydanticField(min_length=2, max_length=100)
    description: str = PydanticField(min_length=20)
    type_contrat: str = PydanticField(default="Stage académique", max_length=80)
    date_limite: date

class OffreRead(OffreCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    createur_id: int

class CandidatureCreate(BaseModel):
    message: str = PydanticField(default="", max_length=2000)

class Inscription(BaseModel):
    nom: str = PydanticField(min_length=2, max_length=100)
    email: EmailStr
    mot_de_passe: str = PydanticField(min_length=8, max_length=128)
