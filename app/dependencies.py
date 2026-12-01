from fastapi import Request, HTTPException
from sqlmodel import Session
from app.models import Utilisateur

def get_user(request: Request, session: Session):
    user_id = request.session.get("user_id")
    return session.get(Utilisateur, user_id) if user_id else None

def require_user(request: Request, session: Session):
    user = get_user(request, session)
    if not user: raise HTTPException(status_code=401, detail="Authentification requise.")
    return user

def can_manage(user: Utilisateur, offre) -> bool:
    return user.role == "admin" or offre.createur_id == user.id
