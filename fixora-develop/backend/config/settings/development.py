"""Development-specific settings."""
from .base import *  # noqa: F401,F403

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Allow all origins during local development
CORS_ALLOW_ALL_ORIGINS = True
