from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from app.config import SECRET_KEY
from app.database import create_db_and_tables, engine
from sqlmodel import Session, select
from datetime import date, timedelta
from app.models import Utilisateur, Offre
from app.security import hash_password
from app.config import APP_ENV, INITIAL_ACCOUNT_NAME, INITIAL_ACCOUNT_EMAIL, INITIAL_ACCOUNT_PASSWORD
from app.routers import auth, pages, api

app=FastAPI(title="Offre de Stage",description="Plateforme universitaire de publication d'offres de stage et de candidatures.",version="1.0.0")
app.add_middleware(SessionMiddleware,secret_key=SECRET_KEY,same_site="lax",https_only=False)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(auth.router)
app.include_router(pages.router)
app.include_router(api.router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    # Jeu de démonstration uniquement en environnement de développement.
    if APP_ENV != "production":
        with Session(engine) as session:
            compte_initial = None
            if INITIAL_ACCOUNT_EMAIL and INITIAL_ACCOUNT_PASSWORD:
                compte_initial = session.exec(select(Utilisateur).where(Utilisateur.email == INITIAL_ACCOUNT_EMAIL)).first()
                if not compte_initial:
                    compte_initial = Utilisateur(
                        nom=INITIAL_ACCOUNT_NAME or "Utilisateur",
                        email=INITIAL_ACCOUNT_EMAIL,
                        mot_de_passe_hash=hash_password(INITIAL_ACCOUNT_PASSWORD),
                    )
                    session.add(compte_initial)
                    session.commit()
                    session.refresh(compte_initial)
            if not session.exec(select(Offre).limit(1)).first():
                createur = compte_initial or session.exec(select(Utilisateur).limit(1)).first()
                if createur:
                    exemples = [
                        Offre(titre="Développeur web junior", entreprise="TechLab", ville="Yaoundé", domaine="Informatique", description="Participez au développement d'une application web moderne. Vous collaborerez avec une équipe produit et découvrirez les bonnes pratiques de développement.", type_contrat="Stage académique", date_limite=date.today()+timedelta(days=30), createur_id=createur.id),
                        Offre(titre="Assistant marketing digital", entreprise="NovaCom", ville="Douala", domaine="Marketing", description="Contribuez à la création de contenus, au suivi des campagnes digitales et à l'analyse des performances de communication.", type_contrat="Stage professionnel", date_limite=date.today()+timedelta(days=24), createur_id=createur.id),
                        Offre(titre="Assistant comptable", entreprise="FinExpert", ville="Yaoundé", domaine="Finance", description="Accompagnez l'équipe dans le classement des pièces, le suivi des opérations et la préparation des documents comptables.", type_contrat="Stage académique", date_limite=date.today()+timedelta(days=18), createur_id=createur.id),
                    ]
                    session.add_all(exemples)
                    session.commit()

@app.exception_handler(404)
async def not_found(request:Request,exc):
    if request.url.path.startswith("/api/"): return JSONResponse(status_code=404,content={"detail":"Ressource introuvable."})
    from fastapi.templating import Jinja2Templates
    return Jinja2Templates(directory="app/templates").TemplateResponse(request,"404.html",{"request":request,"user":None},status_code=404)
