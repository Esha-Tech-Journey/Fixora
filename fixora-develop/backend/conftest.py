"""
Pytest configuration and shared fixtures.
"""

import django
from django.conf import settings

# Setup Django (pytest.ini already sets DJANGO_SETTINGS_MODULE)
if not settings.configured:
    django.setup()