"""
Django settings for bajura ecommerce project.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-*tibo-nnmvdn6!_v*l&5q@nwc!vc39q=9tkzpy!s%!2f@g(&1#'

DEBUG = True

ALLOWED_HOSTS = ['*']

# ── Installed Apps ────────────────────────────────────────────────────────────
# Only ONE app exists: badhu. Do NOT add store/cart/orders/accounts/payments —
# those are not separate apps; all their code lives inside badhu.
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'badhu.apps.BadhuConfig',        # ← your single app
]

# ── Middleware ────────────────────────────────────────────────────────────────
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'bajura.urls'

# ── Templates ─────────────────────────────────────────────────────────────────
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # Both live in badhu/context_processors.py — NOT cart. or store.
                'badhu.context_processors.cart_context',
                'badhu.context_processors.categories_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'bajura.wsgi.application'

# ── Database ──────────────────────────────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ── Password validation ───────────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ── Internationalisation ──────────────────────────────────────────────────────
LANGUAGE_CODE = 'en-us'
TIME_ZONE     = 'Asia/Kathmandu'
USE_I18N      = True
USE_TZ        = True

# ── Static & Media ────────────────────────────────────────────────────────────
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_URL  = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_ROOT = BASE_DIR / 'media'
MEDIA_URL  = '/media/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ── Auth ──────────────────────────────────────────────────────────────────────
LOGIN_URL           = '/login/'          # matches urls.py  path('login/', ...)
LOGIN_REDIRECT_URL  = '/'
LOGOUT_REDIRECT_URL = '/'

# ── Email ─────────────────────────────────────────────────────────────────────
EMAIL_BACKEND      = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'noreply@bajura.com'

# ── Session / Cart ────────────────────────────────────────────────────────────
SESSION_COOKIE_AGE = 1209600   # 2 weeks
CART_SESSION_ID    = 'cart'

# ── Stripe ────────────────────────────────────────────────────────────────────
STRIPE_PUBLIC_KEY = 'pk_test_your_stripe_public_key'
STRIPE_SECRET_KEY = 'sk_test_your_stripe_secret_key'

# ── Pagination ────────────────────────────────────────────────────────────────
PRODUCTS_PER_PAGE = 12
ORDERS_PER_PAGE   = 10
