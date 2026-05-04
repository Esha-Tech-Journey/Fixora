"""
Issue-test settings.

Extends the lightweight default test settings but includes the `issues` app so
issue modules can be imported for fast unit and view-level tests.

This settings module intentionally keeps SQLite and is meant for tests that do
not require real Issue table creation. The Issue model uses PostgreSQL-specific
ArrayField, so DB-backed issue integration tests are out of scope here.
"""

from .test import *  # noqa: F401,F403

LOCAL_APPS = LOCAL_APPS + ["issues"]
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS
