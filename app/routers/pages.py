from datetime import date
from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from app.database import get_session
from app.models import Offre, Utilisateur, Candidature
from app.services.offres import lister_offres, creer_offre, candidater, RegleMetierError
from app.dependencies import get_user, can_manage
from app.schemas import OffreCreate

router=APIRouter()
templates=Jinja2Templates(directory="app/templates")

def context(request, session, **extra):
    user=get_user(request, session)
    return {"request":request,"user":user,"today":date.today(),**extra}

@router.get("/")
def accueil(request: Request, q: str="", domaine: str="", session: Session=Depends(get_session)):
    offres=lister_offres(session,q,domaine)
    domaines=session.exec(select(Offre.domaine).distinct()).all()
    return templates.TemplateResponse(request,"index.html",context(request,session,offres=offres,q=q,domaine=domaine,domaines=domaines))

@router.get("/offres/{offre_id}")
def detail_offre(offre_id:int, request:Request, session:Session=Depends(get_session)):
    offre=session.get(Offre,offre_id)
    if not offre: return templates.TemplateResponse(request,"404.html",context(request,session),status_code=404)
    user=get_user(request,session)
    deja_candidat=False
    if user:
        deja_candidat=session.exec(select(Candidature).where(Candidature.offre_id==offre_id,Candidature.etudiant_id==user.id)).first() is not None
    return templates.TemplateResponse(request,"detail.html",context(request,session,offre=offre,deja_candidat=deja_candidat,can_manage=bool(user and can_manage(user,offre))))

@router.get("/offres/nouvelle")
def nouvelle_offre_page(request:Request,session:Session=Depends(get_session)):
    if not get_user(request,session): return RedirectResponse("/connexion",status_code=303)
    return templates.TemplateResponse(request,"offre_form.html",context(request,session,title="Publier une offre",offre=None))

@router.post("/offres/nouvelle")
def nouvelle_offre(request:Request, titre:str=Form(...),entreprise:str=Form(...),ville:str=Form(...),domaine:str=Form(...),description:str=Form(...),type_contrat:str=Form(...),date_limite:date=Form(...),session:Session=Depends(get_session)):
    user=get_user(request,session)
    if not user: return RedirectResponse("/connexion",status_code=303)
    try:
        offre=creer_offre(session,OffreCreate(titre=titre,entreprise=entreprise,ville=ville,domaine=domaine,description=description,type_contrat=type_contrat,date_limite=date_limite),user.id)
    except (ValueError,RegleMetierError) as exc:
        return templates.TemplateResponse(request,"offre_form.html",context(request,session,title="Publier une offre",offre=None,errors=[str(exc)],values=locals()),status_code=422)
    return RedirectResponse(f"/offres/{offre.id}",status_code=303)

@router.get("/offres/{offre_id}/modifier")
def modifier_page(offre_id:int,request:Request,session:Session=Depends(get_session)):
    user=get_user(request,session); offre=session.get(Offre,offre_id)
    if not user: return RedirectResponse("/connexion",status_code=303)
    if not offre: return RedirectResponse("/",status_code=303)
    if not can_manage(user,offre): return templates.TemplateResponse(request,"403.html",context(request,session),status_code=403)
    return templates.TemplateResponse(request,"offre_form.html",context(request,session,title="Modifier l'offre",offre=offre))

@router.post("/offres/{offre_id}/modifier")
def modifier_offre(offre_id:int,request:Request,titre:str=Form(...),entreprise:str=Form(...),ville:str=Form(...),domaine:str=Form(...),description:str=Form(...),type_contrat:str=Form(...),date_limite:date=Form(...),session:Session=Depends(get_session)):
    user=get_user(request,session); offre=session.get(Offre,offre_id)
    if not user: return RedirectResponse("/connexion",status_code=303)
    if not offre: return RedirectResponse("/",status_code=303)
    if not can_manage(user,offre): return templates.TemplateResponse(request,"403.html",context(request,session),status_code=403)
    try:
        data=OffreCreate(titre=titre,entreprise=entreprise,ville=ville,domaine=domaine,description=description,type_contrat=type_contrat,date_limite=date_limite)
        if date_limite < date.today(): raise RegleMetierError("La date limite doit être aujourd'hui ou dans le futur.")
        for key,value in data.model_dump().items(): setattr(offre,key,value)
        session.add(offre);session.commit()
    except (ValueError,RegleMetierError) as exc:
        return templates.TemplateResponse(request,"offre_form.html",context(request,session,title="Modifier l'offre",offre=offre,errors=[str(exc)]),status_code=422)
    return RedirectResponse(f"/offres/{offre_id}",status_code=303)

@router.post("/offres/{offre_id}/supprimer")
def supprimer_offre(offre_id:int,request:Request,session:Session=Depends(get_session)):
    user=get_user(request,session);offre=session.get(Offre,offre_id)
    if not user: return RedirectResponse("/connexion",status_code=303)
    if not offre: return RedirectResponse("/",status_code=303)
    if not can_manage(user,offre): return templates.TemplateResponse(request,"403.html",context(request,session),status_code=403)
    for candidature in session.exec(select(Candidature).where(Candidature.offre_id == offre_id)).all():
        session.delete(candidature)
    session.delete(offre);session.commit()
    return RedirectResponse("/",status_code=303)

@router.post("/offres/{offre_id}/candidater")
def postuler(offre_id:int,request:Request,message:str=Form(""),session:Session=Depends(get_session)):
    user=get_user(request,session)
    if not user: return RedirectResponse("/connexion",status_code=303)
    offre=session.get(Offre,offre_id)
    if not offre: return RedirectResponse("/",status_code=303)
    try: candidater(session,offre,user.id,message)
    except RegleMetierError as exc:
        deja=session.exec(select(Candidature).where(Candidature.offre_id==offre_id,Candidature.etudiant_id==user.id)).first() is not None
        return templates.TemplateResponse(request,"detail.html",context(request,session,offre=offre,deja_candidat=deja,can_manage=can_manage(user,offre),errors=[str(exc)]),status_code=409)
    return RedirectResponse(f"/offres/{offre_id}?candidature=ok",status_code=303)

@router.get("/mes-candidatures")
def mes_candidatures(request:Request,session:Session=Depends(get_session)):
    user=get_user(request,session)
    if not user: return RedirectResponse("/connexion",status_code=303)
    items=session.exec(select(Candidature).where(Candidature.etudiant_id==user.id).order_by(Candidature.date_candidature.desc())).all()
    return templates.TemplateResponse(request,"mes_candidatures.html",context(request,session,candidatures=items))
