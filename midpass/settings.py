import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-midpass-local-dev-key-change-in-prod')
DEBUG = os.environ.get('DEBUG', 'true').lower() != 'false'
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.staticfiles',
    'tracker',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
]

ROOT_URLCONF = 'midpass.urls'
WSGI_APPLICATION = 'midpass.wsgi.application'
ASGI_APPLICATION = 'midpass.asgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
            ],
        },
    },
]

def _database_config():
    if url := os.environ.get('DATABASE_URL'):
        import dj_database_url
        return {'default': dj_database_url.config(default=url, conn_max_age=600)}

    if os.environ.get('VERCEL'):
        db_path = Path('/tmp/db.sqlite3')
    elif db_path_env := os.environ.get('DB_PATH'):
        db_path = Path(db_path_env)
    else:
        db_path = BASE_DIR / 'db.sqlite3'

    return {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': db_path,
        }
    }


DATABASES = _database_config()

STATIC_URL = '/static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
TIME_ZONE = 'Europe/Moscow'
USE_TZ = True
