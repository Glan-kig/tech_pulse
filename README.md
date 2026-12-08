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
- `HOST_FRONT` : l’URL HTTPS du frontend utilisée dans les e-mails,
  par exemple `https://mon-frontend.pages.dev`.
- `EMAIL_HOST` : serveur SMTP Brevo, par défaut `smtp-relay.brevo.com`.
- `EMAIL_PORT` : port SMTP, par défaut `587` avec STARTTLS.
- `EMAIL_USE_SSL` : `False` pour Brevo sur le port 587.
- `EMAIL_USE_TLS` : `True` pour STARTTLS avec Brevo.
- `EMAIL_HOST_USER` : identifiant SMTP fourni dans Brevo.
- `EMAIL_HOST_PASSWORD` : clé SMTP Brevo (secret).
- `EMAIL_FROM_NAME` : nom affiché de l’expéditeur.
- `EMAIL_FROM_ADDRESS` : adresse d’expéditeur vérifiée ; par défaut,
  `EMAIL_HOST_USER`.
- `CONTACT_EMAIL_RECIPIENT` : adresse qui reçoit les messages du formulaire
  de contact ; par défaut, la valeur de `EMAIL_FROM_ADDRESS`.

Les variables `CORS_ALLOWED` et `THIS_HOST` acceptent des origines séparées par
des espaces. `ALLOWED_HOSTS` accepte des noms séparés par des espaces ou des
virgules.

Pour réduire les classifications comme spam avec un domaine personnalisé :

1. Configurez `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER` et
   `EMAIL_HOST_PASSWORD` avec vos identifiants SMTP Brevo.
2. Vérifiez `EMAIL_FROM_ADDRESS` sur ce fournisseur.
3. Configurez les enregistrements SPF, DKIM et DMARC sur le domaine
   de l’adresse d’expéditeur.
4. Évitez d’envoyer depuis plusieurs services sous des adresses qui ne
   correspondent pas au même domaine.

## Configuration SMTP Brevo

Dans les variables d’environnement de Heroku, renseignez :

```sh
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=<identifiant-smtp-brevo>
EMAIL_HOST_PASSWORD=<clé-smtp-brevo>
EMAIL_FROM_NAME=TechPulse
EMAIL_FROM_ADDRESS=<adresse-expéditeur-vérifiée>
```

L’adresse `EMAIL_FROM_ADDRESS` doit être vérifiée dans Brevo ou appartenir à
un domaine authentifié avec SPF, DKIM et DMARC. Ne commitez jamais
`EMAIL_HOST_PASSWORD` dans le dépôt.

Générez une clé sans l’inscrire dans le dépôt :

```sh
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Après avoir poussé l’image sur Heroku, appliquez les migrations avant d’ouvrir
le trafic :

```sh
heroku run python manage.py migrate -a mon-app
```
