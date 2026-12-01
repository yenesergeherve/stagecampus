from datetime import date
from fastapi import APIRouter, Depends, Request, HTTPException, Response
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from app.database import get_session
from app.models import Offre, Candidature
from app.schemas import OffreCreate, OffreRead, CandidatureCreate
from app.services.offres import lister_offres, candidater, RegleMetierError
from app.dependencies import require_user, can_manage

router=APIRouter(prefix="/api",tags=["API REST"])

@router.get("/offres",response_model=list[OffreRead])
def api_lister(q:str="",domaine:str="",session:Session=Depends(get_session)):
    return lister_offres(session,q,domaine)

@router.get("/offres/{offre_id}",response_model=OffreRead)
def api_detail(offre_id:int,session:Session=Depends(get_session)):
    offre=session.get(Offre,offre_id)
    if not offre: raise HTTPException(404,"Offre introuvable.")
    return offre

@router.post("/offres",response_model=OffreRead,status_code=201)
def api_creer(data:OffreCreate,request:Request,session:Session=Depends(get_session)):
    user=require_user(request,session)
    if data.date_limite < date.today(): raise HTTPException(422,"La date limite doit être dans le futur.")
    offre=Offre(**data.model_dump(),createur_id=user.id)
    session.add(offre);session.commit();session.refresh(offre)
    return JSONResponse(status_code=201,content=OffreRead.model_validate(offre).model_dump(mode="json"),headers={"Location":f"/api/offres/{offre.id}"})

@router.put("/offres/{offre_id}",response_model=OffreRead)
def api_modifier(offre_id:int,data:OffreCreate,request:Request,session:Session=Depends(get_session)):
    user=require_user(request,session);offre=session.get(Offre,offre_id)
    if not offre: raise HTTPException(404,"Offre introuvable.")
    if not can_manage(user,offre): raise HTTPException(403,"Vous ne pouvez pas modifier cette offre.")
    if data.date_limite < date.today(): raise HTTPException(422,"La date limite doit être dans le futur.")
    for key,value in data.model_dump().items(): setattr(offre,key,value)
    session.add(offre);session.commit();session.refresh(offre)
    return offre

@router.delete("/offres/{offre_id}",status_code=204)
def api_supprimer(offre_id:int,request:Request,session:Session=Depends(get_session)):
    user=require_user(request,session);offre=session.get(Offre,offre_id)
    if not offre: raise HTTPException(404,"Offre introuvable.")
    if not can_manage(user,offre): raise HTTPException(403,"Vous ne pouvez pas supprimer cette offre.")
    for candidature in session.exec(select(Candidature).where(Candidature.offre_id == offre_id)).all():
        session.delete(candidature)
    session.delete(offre);session.commit();return Response(status_code=204)

@router.post("/offres/{offre_id}/candidatures",status_code=201)
def api_candidater(offre_id:int,data:CandidatureCreate,request:Request,session:Session=Depends(get_session)):
    user=require_user(request,session);offre=session.get(Offre,offre_id)
    if not offre: raise HTTPException(404,"Offre introuvable.")
    try: candidature=candidater(session,offre,user.id,data.message)
    except RegleMetierError as exc: raise HTTPException(409,str(exc))
    return {"id":candidature.id,"offre_id":offre_id,"etudiant_id":user.id,"statut":candidature.statut}

@router.get("/mes-candidatures")
def api_mes_candidatures(request:Request,session:Session=Depends(get_session)):
    user=require_user(request,session)
    return session.exec(select(Candidature).where(Candidature.etudiant_id==user.id)).all()
