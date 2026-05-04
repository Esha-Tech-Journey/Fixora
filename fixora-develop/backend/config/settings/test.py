"""
Test-specific settings that don't require .env file.

This settings module is used during pytest runs and provides sensible defaults
for all required configuration values. It's optimized for fast test execution
with an in-memory SQLite database and disabled password validators.

Key features:
- No .env file required - works anywhere without setup
- In-memory SQLite database for fast, isolated tests
- Password validators disabled for testing validation logic
- Minimal logging (WARNING level) for clean test output
- In-memory cache for cache-related tests
- All apps and middleware configured

Usage:
    pytest backend/accounts/tests/ -v
    
The DJANGO_SETTINGS_MODULE is set in pytest.ini to automatically use this file.
"""

import os
from datetime import timedelta
from pathlib import Path

# ---------------------------------------------------------------------------
# Path Configuration
# ---------------------------------------------------------------------------
BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent

# ---------------------------------------------------------------------------
# Security (Test-specific values)
# ---------------------------------------------------------------------------
# WARNING: These are test-only defaults. Never use in production!
SECRET_KEY: str = 'test-secret-key-not-for-production-use-only-for-pytest'
DEBUG: bool = True
# Allow testserver and common localhost variants for test framework
ALLOWED_HOSTS: list[str] = ['localhost', '127.0.0.1', 'testserver', '::1']

# ---------------------------------------------------------------------------
# Application Definition
# ---------------------------------------------------------------------------
DJANGO_APPS: list[str] = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS: list[str] = [
    "rest_framework",
    "rest_framework_simplejwt",
    "django_filters",
    "corsheaders",
]

LOCAL_APPS: list[str] = [
    "accounts",
    # Note: 'issues' and 'comments' excluded from test settings because they use
    # PostgreSQL-specific fields (ArrayField) that SQLite doesn't support.
    # Tests should focus on accounts app functionality.
]

INSTALLED_APPS: list[str] = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------
MIDDLEWARE: list[str] = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# ---------------------------------------------------------------------------
# URL Configuration
# ---------------------------------------------------------------------------
ROOT_URLCONF: str = "config.urls"

TEMPLATES: list[dict] = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION: str = "config.wsgi.application"

# ---------------------------------------------------------------------------
# Database (In-memory SQLite for tests)
# ---------------------------------------------------------------------------
DATABASES: dict = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# ---------------------------------------------------------------------------
# Password Validation
# ---------------------------------------------------------------------------
# Disable Django's default password validators for faster test execution
# This allows testing of weak passwords and validation logic independently
AUTH_PASSWORD_VALIDATORS: list[dict] = []

# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------
LANGUAGE_CODE: str = "en-us"
TIME_ZONE: str = "UTC"
USE_I18N: bool = True
USE_TZ: bool = True

# ---------------------------------------------------------------------------
# Static Files
# ---------------------------------------------------------------------------
STATIC_URL: str = "static/"

# ---------------------------------------------------------------------------
# Default Primary Key
# ---------------------------------------------------------------------------
DEFAULT_AUTO_FIELD: str = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Email Configuration (Console backend for tests)
# ---------------------------------------------------------------------------
# Use console email backend - prints emails to console instead of sending
# Useful for testing email-related functionality without external services
EMAIL_BACKEND: str = "django.core.mail.backends.console.EmailBackend"

# ---------------------------------------------------------------------------
# Custom User Model
# ---------------------------------------------------------------------------
# Uses CustomUser model which extends Django's AbstractUser
# Enforces unique email for all user accounts
AUTH_USER_MODEL: str = "accounts.CustomUser"

# ---------------------------------------------------------------------------
# REST Framework
# ---------------------------------------------------------------------------
REST_FRAMEWORK: dict = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "common.pagination.StandardPagination",
    "PAGE_SIZE": 10,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "100/hour",
        "user": "1000/hour",
        "login": "10/minute",  # Custom throttle for login endpoint
        "create": "30/minute",  # Custom throttle for create operations
    },
}

# ---------------------------------------------------------------------------
# JWT Configuration
# ---------------------------------------------------------------------------
SIMPLE_JWT: dict = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": True,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
CORS_ALLOW_ALL_ORIGINS: bool = True  # Allow all origins for testing

# ---------------------------------------------------------------------------
# Caching (In-memory for tests)
# ---------------------------------------------------------------------------
# Use in-memory cache backend for fast, isolated test execution
# No cache persistence needed in tests - fresh cache per test session
CACHES: dict = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-snowflake-test-cache",
    }
}

# ---------------------------------------------------------------------------
# Logging (Minimal for tests)
# ---------------------------------------------------------------------------
# Reduce logging noise during tests - only show warnings and above
# This keeps test output clean and focused on test results
LOGGING: dict = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "WARNING",  # Only show warnings and errors during tests
    },
    # Suppress verbose third-party loggers
    "loggers": {
        "django": {"level": "WARNING"},
        "django.db.backends": {"level": "WARNING"},
        "rest_framework": {"level": "WARNING"},
    },
}
