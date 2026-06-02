"""
Configuración del proyecto ERP ServerLess.
Lee todos los secretos desde variables de entorno (.env en desarrollo, Lambda env vars en producción).
"""
import environ
from pathlib import Path

# ── Rutas ───────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent

# ── Variables de entorno ────────────────────────────────────────────────────
env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ['*']),
)
environ.Env.read_env(BASE_DIR / '.env')

# ── Seguridad ───────────────────────────────────────────────────────────────
SECRET_KEY    = env('SECRET_KEY')
DEBUG         = env('DEBUG')
ALLOWED_HOSTS = env('ALLOWED_HOSTS')

# ── Apps instaladas ─────────────────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Terceros
    'corsheaders',   # CORS para la app móvil
    # Apps del proyecto
    'tenants',
    'clientes',
    'productos',
    'ventas',
]

# ── Middleware ──────────────────────────────────────────────────────────────
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',          # Debe ir primero
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',      # Estáticos sin S3
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # CSRF desactivado — API stateless consumida por app móvil
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'serverLess.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'serverLess.wsgi.application'

# ── Base de datos ────────────────────────────────────────────────────────────
# Local  → SQLite en la raíz del proyecto
# Lambda → SQLite en /tmp (único directorio escribible en Lambda)
import os as _os
_en_lambda  = bool(_os.environ.get('AWS_LAMBDA_FUNCTION_NAME'))
_ruta_db    = '/tmp/db.sqlite3' if _en_lambda else str(BASE_DIR / 'db.sqlite3')

DATABASES = {
    'default': env.db('DATABASE_URL', default=f'sqlite:///{_ruta_db}')
}

# ── Archivos estáticos ───────────────────────────────────────────────────────
STATIC_URL  = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# ── CORS ─────────────────────────────────────────────────────────────────────
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_HEADERS = ['content-type', 'x-api-key', 'authorization']

# ── Localización ─────────────────────────────────────────────────────────────
LANGUAGE_CODE = 'es'
TIME_ZONE     = 'America/La_Paz'
USE_I18N      = True
USE_TZ        = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
