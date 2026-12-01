# Offre de Stage — Plateforme d'offres de stage

Projet fil rouge de **Conception Web 1 — sujet 7 : Offres de stage**. Offre de Stage permet aux étudiants de consulter des offres, de créer un compte et de candidater. Les utilisateurs connectés peuvent publier leurs offres et gérer celles dont ils sont les auteurs.

## Fonctionnalités

- Liste des offres avec recherche par titre, entreprise ou ville et filtre par domaine.
- Consultation du détail d'une offre.
- Inscription, connexion et déconnexion avec mot de passe haché (PBKDF2-HMAC-SHA256 + sel) et session signée.
- Création, modification et suppression d'offres (auteur de l'offre ou rôle administrateur).
- Candidature avec message facultatif et page « Mes candidatures ».
- Règle métier vérifiée côté serveur : un étudiant ne peut candidater qu'une seule fois à une offre et aucune candidature n'est acceptée après la date limite.
- API REST JSON sous `/api`, validation Pydantic, codes HTTP documentés dans `CONCEPTION.md`.
- Interaction progressive avec `fetch` pour filtrer les cartes ; la recherche GET classique reste disponible sans JavaScript.

## Lancer sans Docker (méthode d'évaluation prioritaire)

Python 3.11 ou 3.12 recommandé.

```bash
python -m venv .venv
# Windows : .venv\\Scripts\\activate
# Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
# Copier .env.example vers .env puis modifier SECRET_KEY (chargé automatiquement)
uvicorn app.main:app --reload
```

Ouvrir ensuite `http://127.0.0.1:8000`. La base SQLite `offredestage.db` est créée automatiquement au premier démarrage. L'API interactive est disponible sur `/docs`.

### Compte initial personnel

Le compte initial est créé uniquement si `INITIAL_ACCOUNT_EMAIL` et `INITIAL_ACCOUNT_PASSWORD` sont renseignés dans votre fichier `.env` local. Le fichier `.env.example` contient les noms et l'adresse du propriétaire du projet comme valeurs de départ.

1. Copiez `.env.example` vers `.env`.
2. Dans `.env`, remplacez `INITIAL_ACCOUNT_PASSWORD` par un nouveau mot de passe fort que vous n'utilisez nulle part ailleurs.
3. Ne partagez jamais le fichier `.env` et ne l'ajoutez pas à GitHub. Le mot de passe est haché avant d'être enregistré dans la base.

Le compte initial utilise le nom **YENE AMOUGUI SERGE HERVE** et l'adresse **yenesergeherve@gmail.com**.

## Lancer avec Docker

```bash
# Définir une clé de session robuste dans l'environnement avant lancement
# Linux/macOS : export SECRET_KEY='une-cle-longue-et-aleatoire'
# PowerShell : $env:SECRET_KEY='une-cle-longue-et-aleatoire'
docker compose up --build
```

L'application est accessible sur `http://localhost:8000`. PostgreSQL est utilisé dans cette configuration. Les identifiants PostgreSQL du compose sont des identifiants de développement : les remplacer avant tout déploiement réel.

## Tests automatisés

```bash
pytest -q
```

Les tests couvrent notamment le hachage des mots de passe, la candidature, le refus d'une candidature en doublon, le refus après date limite, l'API publique, la protection des écritures et l'accueil.

## Arborescence

- `app/` : application FastAPI, modèles SQLModel, routeurs, services, templates Jinja2 et CSS/JS.
- `tests/` : tests pytest.
- `maquettes/` : maquettes fil de fer des écrans principaux.
- `captures/` : aperçus de référence des écrans. Ils servent de visuels de conception ; remplacer par 4 à 6 captures prises dans le navigateur après exécution locale avant la remise finale si l'enseignant exige des captures de l'application en fonctionnement.
- `CONCEPTION.md` : conception, profils, récits, routes, schéma de données.

## Limites connues et points à renforcer

- L'envoi de CV/pièces jointes et les notifications e-mail ne sont pas inclus dans le périmètre de cette première version.
- La protection CSRF des formulaires HTML et une politique HTTPS/cookies sécurisés doivent être activées avant mise en production. `https_only` est désactivé pour faciliter le lancement local.
- Les identifiants PostgreSQL du fichier compose sont uniquement destinés au développement.
- La suppression d'une offre supprime également ses candidatures associées ; une politique d'archivage pourrait être ajoutée.
- Les visuels de `captures/` sont des rendus PNG des maquettes SVG et non des captures navigateur certifiant une exécution. Si l'enseignant exige des captures réelles, démarrer l'application et remplacer ces rendus par des captures du navigateur (desktop et mobile).

## Déclaration d'utilisation d'outils d'intelligence artificielle

Une assistance par intelligence artificielle a été utilisée pour aider à structurer le projet, rédiger une partie du code et préparer la documentation. Le fonctionnement, les choix techniques et le contenu doivent être relus, compris, testés et adaptés par l'étudiant avant remise.
