"""WSGI config for ZynBox project."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "zynbox.settings")

application = get_wsgi_application()
