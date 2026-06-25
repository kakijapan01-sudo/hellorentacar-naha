# Hello Rentacar Naha Fleet Management

Django admin-first rental car fleet management system for vehicles, reservations, dispatches, and repairs.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Open `/admin` and sign in to Django admin.

## Render deployment

Create a Render Web Service and set:

- Build Command: `./build.sh`
- Start Command: `gunicorn fleet.wsgi:application`
- Environment variables:
  - `DJANGO_SECRET_KEY`: a strong secret value
  - `DATABASE_URL`: Render PostgreSQL connection string
  - `ALLOWED_HOSTS`: your Render host, for example `hellorentacar-naha.onrender.com`
  - `CSRF_TRUSTED_ORIGINS`: your Render URL, for example `https://your-app.onrender.com`

The app uses SQLite locally when `DATABASE_URL` is not set, and PostgreSQL in production when it is set.
