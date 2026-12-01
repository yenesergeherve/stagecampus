# CONCEPTION — Offre de Stage

## 1. Présentation du sujet

**Sujet 7 — Offres de stage** du cahier des charges. Les deux entités métier principales sont `Offre` et `Candidature`. La candidature relie un étudiant à une offre. La règle métier obligatoire est appliquée par le serveur : **une seule candidature par étudiant et par offre ; aucune candidature après la date limite**.

## 2. Profils d'utilisateurs

- **Visiteur** : consulte la liste et le détail des offres ; peut créer un compte ou se connecter.
- **Étudiant connecté** : réalise toutes les actions du visiteur, candidate à une offre et consulte ses candidatures ; ne peut pas candidater deux fois à la même offre.
- **Recruteur / auteur d'offre** : utilisateur connecté qui publie une offre et peut modifier ou supprimer ses propres offres.
- **Administrateur** : rôle prévu dans le modèle ; peut gérer toutes les offres. L'attribution du rôle admin se fait hors interface dans cette version.

## 3. Récits utilisateurs

1. En tant que visiteur, je veux parcourir les offres afin d'identifier un stage pertinent.
2. En tant que visiteur, je veux rechercher par mot-clé et filtrer par domaine afin de réduire les résultats.
3. En tant qu'étudiant, je veux créer un compte et me connecter afin de gérer mon parcours.
4. En tant qu'étudiant connecté, je veux envoyer ma candidature à une offre encore ouverte.
5. En tant qu'étudiant, je veux consulter mes candidatures afin de suivre les offres auxquelles j'ai répondu.
6. En tant que recruteur, je veux publier, modifier et supprimer mes offres afin de maintenir des annonces à jour.
7. En tant que système, je dois refuser les doublons et les candidatures tardives afin de garantir la règle métier.

## 4. Arborescence des pages

```text
/
├── /offres/{id}                 détail d'une offre
├── /offres/nouvelle             formulaire de création (connecté)
├── /offres/{id}/modifier        formulaire de modification (auteur/admin)
├── /mes-candidatures            candidatures de l'étudiant connecté
├── /inscription                 création de compte
├── /connexion                   authentification
└── POST /deconnexion            fermeture de session
```

Toutes les pages HTML héritent de `base.html`. Elles sont construites avec Jinja2 et HTML sémantique. La mise en page est responsive, mobile-first, avec Flexbox et Grid. La recherche GET reste opérationnelle sans JavaScript.

## 5. API REST — routes et statuts

| Méthode | Chemin | Authentification / règle | Réponses principales |
|---|---|---|---|
| GET | `/api/offres` | Public ; paramètres `q`, `domaine` | 200 |
| GET | `/api/offres/{id}` | Public | 200, 404 |
| POST | `/api/offres` | Connecté | 201 + en-tête `Location`, 401, 422 |
| PUT | `/api/offres/{id}` | Auteur/admin | 200, 401, 403, 404, 422 |
| DELETE | `/api/offres/{id}` | Auteur/admin | 204, 401, 403, 404 |
| POST | `/api/offres/{id}/candidatures` | Connecté ; règle métier | 201, 401, 404, 409, 422 |
| GET | `/api/mes-candidatures` | Connecté | 200, 401 |

Les formulaires HTML utilisent POST/Redirect/GET avec redirection 303 après succès. Les erreurs de validation sont présentées en français. Les opérations d'écriture de l'API vérifient la session : 401 si non connecté et 403 si l'utilisateur ne possède pas les droits.

## 6. Modèle de données

```text
UTILISATEUR (1) ─────────── (N) OFFRE
     │                           │
     │ (1)                       │ (1)
     │                           │
     └──────── (N) CANDIDATURE (N)┘
```

| Table | Champs essentiels | Contraintes / relations |
|---|---|---|
| `utilisateur` | id, nom, email, mot_de_passe_hash, role | PK id ; email unique ; rôle par défaut `etudiant` |
| `offre` | id, titre, entreprise, ville, domaine, description, type_contrat, date_limite, date_publication, createur_id | PK id ; FK `createur_id` → utilisateur.id |
| `candidature` | id, etudiant_id, offre_id, date_candidature, message, statut | PK id ; FK vers utilisateur et offre |

La relation candidature/étudiant/offre est vérifiée par le service métier avant insertion. Une contrainte SQL unique composite `(etudiant_id, offre_id)` et un traitement des collisions transactionnelles renforcent cette règle même en cas de requêtes simultanées.

## 7. Architecture logicielle

- `app/routers/pages.py` : routes HTML et motif POST/Redirect/GET.
- `app/routers/api.py` : endpoints REST JSON.
- `app/routers/auth.py` : inscription, connexion, déconnexion.
- `app/services/offres.py` : règles métier centralisées.
- `app/models.py` : tables SQLModel et relations.
- `app/schemas.py` : validation Pydantic.
- `app/database.py` : moteur SQL et sessions ; URL lue depuis `DATABASE_URL`.
- `app/security.py` : hachage salé PBKDF2 et vérification des mots de passe.
- `app/templates/` et `app/static/` : interface Jinja2, CSS responsive et JavaScript progressif.

## 8. Sécurité et accessibilité

Mots de passe jamais stockés en clair ; sessions signées ; opérations d'écriture protégées ; requêtes construites via SQLModel ; échappement Jinja2 activé ; labels associés aux champs ; structure de titres et navigation sémantique ; état de recherche accessible. Avant déploiement public : activer HTTPS, cookies `Secure`, protection CSRF et politique de secrets adaptée.
