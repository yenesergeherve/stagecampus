from datetime import date
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError
from app.models import Offre, Candidature
from app.schemas import OffreCreate

class RegleMetierError(Exception): pass

def lister_offres(session: Session, q: str = "", domaine: str = ""):
    statement = select(Offre).where(Offre.date_limite >= date.today()).order_by(Offre.date_publication.desc())
    if q:
        statement = statement.where((Offre.titre.contains(q)) | (Offre.entreprise.contains(q)) | (Offre.ville.contains(q)))
    if domaine:
        statement = statement.where(Offre.domaine == domaine)
    return session.exec(statement).all()

def creer_offre(session: Session, data: OffreCreate, createur_id: int):
    if data.date_limite < date.today():
        raise RegleMetierError("La date limite doit être aujourd'hui ou dans le futur.")
    offre = Offre(**data.model_dump(), createur_id=createur_id)
    session.add(offre); session.commit(); session.refresh(offre)
    return offre

def candidater(session: Session, offre: Offre, etudiant_id: int, message: str = ""):
    if offre.date_limite < date.today():
        raise RegleMetierError("La date limite de cette offre est dépassée.")
    existante = session.exec(select(Candidature).where(
        Candidature.etudiant_id == etudiant_id, Candidature.offre_id == offre.id
    )).first()
    if existante:
        raise RegleMetierError("Vous avez déjà candidaté à cette offre.")
    candidature = Candidature(etudiant_id=etudiant_id, offre_id=offre.id, message=message)
    session.add(candidature)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise RegleMetierError("Vous avez déjà candidaté à cette offre.")
    session.refresh(candidature)
    return candidature
