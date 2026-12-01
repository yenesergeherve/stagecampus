from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from app.database import get_session
from app.models import Utilisateur
from app.security import hash_password, verify_password

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/inscription", name="inscription")
def inscription_page(request: Request):
    return templates.TemplateResponse(request, "inscription.html", {"title":"Créer un compte"})

@router.post("/inscription")
def inscription(request: Request, nom: str = Form(...), email: str = Form(...), mot_de_passe: str = Form(...), session: Session = Depends(get_session)):
    errors=[]
    if len(nom.strip()) < 2: errors.append("Le nom doit contenir au moins 2 caractères.")
    if len(mot_de_passe) < 8: errors.append("Le mot de passe doit contenir au moins 8 caractères.")
    if session.exec(select(Utilisateur).where(Utilisateur.email == email.lower().strip())).first(): errors.append("Cette adresse e-mail est déjà utilisée.")
    if errors:
        return templates.TemplateResponse(request, "inscription.html", {"title":"Créer un compte", "errors":errors, "nom":nom, "email":email}, status_code=422)
    user=Utilisateur(nom=nom.strip(), email=email.lower().strip(), mot_de_passe_hash=hash_password(mot_de_passe))
    session.add(user); session.commit(); session.refresh(user)
    request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)

@router.get("/connexion", name="connexion")
def connexion_page(request: Request):
    return templates.TemplateResponse(request, "connexion.html", {"title":"Connexion"})

@router.post("/connexion")
def connexion(request: Request, email: str = Form(...), mot_de_passe: str = Form(...), session: Session = Depends(get_session)):
    user=session.exec(select(Utilisateur).where(Utilisateur.email == email.lower().strip())).first()
    if not user or not verify_password(mot_de_passe, user.mot_de_passe_hash):
        return templates.TemplateResponse(request, "connexion.html", {"title":"Connexion", "errors":["Adresse e-mail ou mot de passe incorrect."], "email":email}, status_code=401)
    request.session.clear(); request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)

@router.post("/deconnexion")
def deconnexion(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)
