"""
Django settings for ZynBox — All-in-One Social Media Video & Audio Downloader.

Unified backend serving the ZynBox Web Platform and Android Mobile App
with async yt-dlp extraction, direct streaming download proxy, JWT + Social
OAuth (Google & Facebook via django-allauth), Download History, and AdSlots.
"""
from datetime import timedelta
import os
from pathlib import Path
import tempfile

from dotenv import load_dotenv
import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env_file = BASE_DIR / ".env"
if env_file.exists():
    load_dotenv(env_file)

env = environ.Env(
    DEBUG=(bool, True),
    ALLOWED_HOSTS=(list, ["zynbox.duckdns.org", "84.12.173.252", "localhost", "127.0.0.1", "10.0.2.2"]),
    CSRF_TRUSTED_ORIGINS=(list, ["https://zynbox.duckdns.org", "http://zynbox.duckdns.org", "http://84.12.173.252"]),
    CORS_ALLOWED_ORIGINS=(list, ["https://zynbox.duckdns.org", "http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"]),
    CORS_ALLOW_ALL_ORIGINS=(bool, False),
    JWT_ACCESS_TOKEN_LIFETIME_MINUTES=(int, 60),
    JWT_REFRESH_TOKEN_LIFETIME_DAYS=(int, 30),
    DOWNLOADER_TIMEOUT_SECONDS=(int, 25),
    DOWNLOADER_CACHE_TTL=(int, 300),
    DOWNLOADER_RATE_LIMIT_ANON=(str, "20/hour"),
    DOWNLOADER_RATE_LIMIT_USER=(str, "60/hour"),
    DOWNLOADER_IP_RATE_LIMIT=(str, "15/min"),
    DOWNLOADER_TEMP_MAX_AGE_SECONDS=(int, 900),
)

if env_file.exists():
    environ.Env.read_env(env_file)

# Core Security
SECRET_KEY = env(
    "SECRET_KEY",
    default="django-insecure-zynbox-dev-only-change-in-production",
)
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env("CSRF_TRUSTED_ORIGINS")

# Reverse-Proxy HTTPS Detection (Nginx + Let's Encrypt)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

# Standard HTTP Security Headers (enforced via SecurityMiddleware & XFrameOptionsMiddleware;
# compatible with inline Adsterra banners and /api/ endpoints)
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# Application Definition
INSTALLED_APPS = [
    # Django built-in apps
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    # Third-party apps
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "adrf",
    "django_filters",
    "drf_spectacular",
    # Social Auth (django-allauth: Google & Facebook)
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    "allauth.socialaccount.providers.facebook",
    # ZynBox local apps
    "apps.users.apps.UsersConfig",
    "apps.downloader.apps.DownloaderConfig",
    "apps.ads.apps.AdsConfig",
    "apps.web.apps.WebConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "apps.web.middleware.CrawlBudgetNoIndexMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "zynbox.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.web.context_processors.zynbox_context",
            ],
        },
    },
]

WSGI_APPLICATION = "zynbox.wsgi.application"
ASGI_APPLICATION = "zynbox.asgi.application"

# Database (PostgreSQL via DATABASE_URL in production, SQLite locally)
DATABASE_URL = env("DATABASE_URL", default="")
if DATABASE_URL:
    DATABASES = {"default": env.db("DATABASE_URL")}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# Caching (Redis if configured, multi-worker FileBasedCache in production, LocMemCache in dev/tests)
REDIS_URL = env("REDIS_URL", default="")
if REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": REDIS_URL,
            "OPTIONS": {
                "CLIENT_CLASS": "django_redis.client.DefaultClient",
            },
        }
    }
elif not DEBUG:
    _CACHE_DIR = Path(tempfile.gettempdir()) / "zynbox_django_cache"
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
            "LOCATION": str(_CACHE_DIR),
            "TIMEOUT": 300,
            "OPTIONS": {"MAX_ENTRIES": 2000},
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "zynbox-local-cache",
        }
    }

# Custom User Model & Authentication Backends
AUTH_USER_MODEL = "users.User"

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

# django-allauth Configuration (Google & Facebook Social Login)
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
FACEBOOK_APP_ID = os.environ.get("FACEBOOK_APP_ID", "").strip()
FACEBOOK_APP_SECRET = os.environ.get("FACEBOOK_APP_SECRET", "").strip()

ACCOUNT_USER_MODEL_USERNAME_FIELD = "username"
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "username*"]
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_LOGOUT_ON_GET = True
SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_LOGIN_ON_GET = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"

_google_provider_cfg = {
    "SCOPE": ["profile", "email"],
    "AUTH_PARAMS": {"access_type": "online"},
}
if GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET:
    _google_provider_cfg["APPS"] = [
        {
            "client_id": GOOGLE_CLIENT_ID,
            "secret": GOOGLE_CLIENT_SECRET,
            "key": "",
        }
    ]

_facebook_provider_cfg = {
    "METHOD": "oauth2",
    "SCOPE": ["email", "public_profile"],
    "FIELDS": ["id", "email", "name", "first_name", "last_name"],
}
if FACEBOOK_APP_ID and FACEBOOK_APP_SECRET:
    _facebook_provider_cfg["APPS"] = [
        {
            "client_id": FACEBOOK_APP_ID,
            "secret": FACEBOOK_APP_SECRET,
            "key": "",
        }
    ]

SOCIALACCOUNT_PROVIDERS = {
    "google": _google_provider_cfg,
    "facebook": _facebook_provider_cfg,
}

# Password Validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static & Media Files
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# CORS Settings (Web frontend + Mobile API clients)
CORS_ALLOWED_ORIGINS = env("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_ALL_ORIGINS = env("CORS_ALLOW_ALL_ORIGINS")
CORS_ALLOW_CREDENTIALS = True

# Django REST Framework (JWT for Mobile/API + Session for Google/Facebook Web OAuth)
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ),
    "DEFAULT_PAGINATION_CLASS": "zynbox.core.pagination.StandardResultsSetPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_RATES": {
        "anon": "200/hour",
        "user": "1000/hour",
        "downloader_anon": env("DOWNLOADER_RATE_LIMIT_ANON"),
        "downloader_user": env("DOWNLOADER_RATE_LIMIT_USER"),
        "downloader_ip_burst": env("DOWNLOADER_IP_RATE_LIMIT"),
    },
    "EXCEPTION_HANDLER": "zynbox.core.exceptions.custom_exception_handler",
}

# SimpleJWT Configuration
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=env("JWT_ACCESS_TOKEN_LIFETIME_MINUTES")),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=env("JWT_REFRESH_TOKEN_LIFETIME_DAYS")),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "ALGORITHM": "HS256",
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}

# OpenAPI / Swagger Documentation (drf-spectacular)
SPECTACULAR_SETTINGS = {
    "TITLE": "ZynBox All-in-One Video & Audio Downloader API",
    "DESCRIPTION": (
        "REST API backend for the ZynBox Social Media Video & Audio Downloader platform "
        "(Web + Android). Supports YouTube, TikTok (No-Watermark), Instagram, Facebook, "
        "X/Twitter, Pinterest, and Reddit extraction, direct streaming attachment downloads, "
        "JWT + Google/Facebook social auth, Download History, and dynamic AdSlot monetization."
    ),
    "VERSION": "2.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}

# Social Media Downloader Settings
DOWNLOADER_TIMEOUT_SECONDS = env("DOWNLOADER_TIMEOUT_SECONDS")
DOWNLOADER_CACHE_TTL = env("DOWNLOADER_CACHE_TTL")
DOWNLOADER_TEMP_MAX_AGE_SECONDS = env("DOWNLOADER_TEMP_MAX_AGE_SECONDS")
WHITENOISE_MAX_AGE = 31536000 if not DEBUG else 0

# Logging
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "[{asctime}] {levelname} {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "apps": {
            "handlers": ["console"],
            "level": "DEBUG" if DEBUG else "INFO",
            "propagate": False,
        },
    },
}
