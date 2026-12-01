from datetime import date, timedelta
from sqlmodel import select
from app.models import Utilisateur, Offre, Candidature
from app.security import hash_password, verify_password
from app.services.offres import candidater, RegleMetierError


def creer_donnees(session):
    user=Utilisateur(nom="Amina Test",email="amina@example.com",mot_de_passe_hash=hash_password("motdepasse123"))
    session.add(user);session.commit();session.refresh(user)
    offre=Offre(titre="Développeur web junior",entreprise="TechLab",ville="Yaoundé",domaine="Informatique",description="Participer au développement d'une application web.",date_limite=date.today()+timedelta(days=10),createur_id=user.id)
    session.add(offre);session.commit();session.refresh(offre)
    return user,offre


def test_hash_mot_de_passe_est_verifiable():
    encoded=hash_password("secret-solide")
    assert encoded != "secret-solide"
    assert verify_password("secret-solide",encoded)
    assert not verify_password("mauvais",encoded)


def test_candidature_est_enregistree(session):
    user,offre=creer_donnees(session)
    candidature=candidater(session,offre,user.id,"Très motivé par cette mission.")
    assert candidature.id is not None
    assert candidature.offre_id == offre.id


def test_un_etudiant_ne_peut_pas_candidater_deux_fois(session):
    user,offre=creer_donnees(session)
    candidater(session,offre,user.id)
    try:
        candidater(session,offre,user.id)
        assert False, "Une seconde candidature aurait dû être refusée"
    except RegleMetierError as exc:
        assert "déjà candidaté" in str(exc)


def test_offre_echue_refuse_la_candidature(session):
    user,offre=creer_donnees(session)
    offre.date_limite=date.today()-timedelta(days=1);session.add(offre);session.commit()
    try:
        candidater(session,offre,user.id)
        assert False, "La candidature aurait dû être refusée"
    except RegleMetierError as exc:
        assert "dépassée" in str(exc)


def test_api_offres_publiques(client,session):
    user,offre=creer_donnees(session)
    response=client.get("/api/offres")
    assert response.status_code == 200
    assert response.json()[0]["titre"] == "Développeur web junior"


def test_api_ecriture_refusee_sans_connexion(client):
    response=client.post("/api/offres",json={})
    assert response.status_code == 401


def test_page_accueil_est_accessible(client):
    response=client.get("/")
    assert response.status_code == 200
    assert "Offre de Stage" in response.text
