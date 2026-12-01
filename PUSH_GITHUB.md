# Publier Offre de Stage sur votre compte GitHub

Le ZIP contient le projet prêt à être initialisé en dépôt Git. La publication nécessite votre connexion GitHub ; aucun identifiant ni jeton n'est inclus dans l'archive.

1. Décompressez `Offre_de_Stage.zip` dans un dossier.
2. Sur GitHub, créez un nouveau dépôt vide nommé `offre-de-stage` (ne cochez pas l'ajout automatique d'un README, d'une licence ou d'un `.gitignore`).
3. Ouvrez un terminal dans le dossier `offre-de-stage` décompressé et exécutez :

```bash
git init
git add .
git commit -m "Initialisation du projet Offre de Stage - sujet 7"
git branch -M main
git remote add origin https://github.com/VOTRE-PSEUDO/offre-de-stage.git
git push -u origin main
```

Remplacez `VOTRE-PSEUDO` par votre nom GitHub. Le dépôt pourra ensuite être partagé avec l'enseignant. Vérifiez les règles de confidentialité du dépôt et ajoutez l'enseignant comme collaborateur s'il doit être privé.

Avant l'envoi, lancez l'application et les tests en suivant `README.md`. Ne poussez jamais votre fichier `.env`, votre base de données locale, ni votre environnement `.venv` : ils sont exclus par `.gitignore`.
