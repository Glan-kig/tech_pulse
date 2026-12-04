### tech_pulse

our application aims to help students always stay up-to-date on the advanced technology

## Structure of project

## test

## Déploiement du backend sur Heroku

Le backend est construit à partir du `Dockerfile` à la racine du dépôt. Le serveur
Gunicorn écoute le port fourni par Heroku (`PORT`). Les fichiers statiques sont
collectés pendant la construction de l’image.

Avant le premier déploiement, configurez les variables d’environnement dans
Heroku (Settings > Config Vars) :

- `SECRET_KEY` : une clé Django secrète, propre à l’application.
- `DEBUG` : `False`.
- `ALLOWED_HOSTS` : le domaine Heroku, par exemple `mon-app.herokuapp.com`.
- `DATABASE_URL` : l’URL PostgreSQL de Supabase (gardez-la privée).
- `CORS_ALLOWED` : l’origine du frontend Cloudflare, par exemple
  `https://mon-frontend.pages.dev`.
- `THIS_HOST` : l’URL HTTPS du backend Heroku, par exemple
  `https://mon-app.herokuapp.com`.

Les variables `CORS_ALLOWED` et `THIS_HOST` acceptent des origines séparées par
des espaces. `ALLOWED_HOSTS` accepte des noms séparés par des espaces ou des
virgules.

Générez une clé sans l’inscrire dans le dépôt :

```sh
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Après avoir poussé l’image sur Heroku, appliquez les migrations avant d’ouvrir
le trafic :

```sh
heroku run python manage.py migrate -a mon-app
```
