import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
env = os.environ.get
DEBUG = env('DEBUG', '1') == '1'          # di server WAJIB DEBUG=0
SECRET_KEY = env('SECRET_KEY') or ('hanya-untuk-laptop' if DEBUG else None)
ALLOWED_HOSTS = env('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
INSTALLED_APPS = ['soal', 'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
                  'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'django.contrib.sessions.middleware.SessionMiddleware',
              'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware',
              'django.contrib.auth.middleware.AuthenticationMiddleware', 'django.contrib.messages.middleware.MessageMiddleware',
              'django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'APP_DIRS': True, 'OPTIONS': {'context_processors': [
    'django.template.context_processors.request', 'django.contrib.auth.context_processors.auth',
    'django.contrib.messages.context_processors.messages']}}]
if env('DB_NAME'):   # MySQL
    DATABASES = {'default': {'ENGINE': 'django.db.backends.mysql', 'NAME': env('DB_NAME'), 'USER': env('DB_USER'),
        'PASSWORD': env('DB_PASSWORD'), 'HOST': env('DB_HOST', 'localhost'), 'PORT': env('DB_PORT', '3306'),
        'OPTIONS': {'charset': 'utf8mb4'}}}
else:                # SQLite untuk coba di laptop
    DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}
AUTH_PASSWORD_VALIDATORS = [{'NAME': f'django.contrib.auth.password_validation.{n}'} for n in ('MinimumLengthValidator', 'CommonPasswordValidator')]
LANGUAGE_CODE, TIME_ZONE, USE_TZ = 'id', 'Asia/Jakarta', True
STATIC_URL, STATIC_ROOT = '/static/', BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL, LOGIN_REDIRECT_URL, LOGOUT_REDIRECT_URL = '/akun/login/', '/matkul/', '/'
if env('EMAIL_HOST'):
    EMAIL_HOST, EMAIL_PORT, EMAIL_USE_TLS = env('EMAIL_HOST'), int(env('EMAIL_PORT', '587')), True
    EMAIL_HOST_USER, EMAIL_HOST_PASSWORD = env('EMAIL_USER'), env('EMAIL_PASSWORD')
    DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
if not DEBUG:
    SECURE_SSL_REDIRECT = SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
