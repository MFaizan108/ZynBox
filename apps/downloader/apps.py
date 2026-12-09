import sys

from django.apps import AppConfig

_SKIP_CLEANUP_COMMANDS = {
    "test",
    "migrate",
    "makemigrations",
    "collectstatic",
    "check",
    "shell",
    "createsuperuser",
    "seed_zynbox",
}


class DownloaderConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.downloader"
    label = "downloader"
    verbose_name = "Social Media Video Downloader"

    def ready(self):
        # Start periodic 15-min stale temp cleanup thread in web server processes (Gunicorn/Uvicorn/runserver)
        if any(cmd in sys.argv for cmd in _SKIP_CLEANUP_COMMANDS):
            return
        from .cleanup import start_background_cleanup_daemon

        start_background_cleanup_daemon()
