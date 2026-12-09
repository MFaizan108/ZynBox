"""Automatic background & on-demand cleanup for temporary yt-dlp/ffmpeg media directories."""
from __future__ import annotations

import logging
from pathlib import Path
import shutil
import tempfile
import threading
import time

from django.conf import settings

logger = logging.getLogger(__name__)

TEMP_PREFIXES: tuple[str, ...] = (
    "zynbox_prep_",
    "zynbox_dl_",
    "zynbox_merge_",
    "zynbox_ytdlp_",
)
DEFAULT_STALE_MAX_AGE_SECONDS = 900  # 15 minutes
DEFAULT_SWEEP_INTERVAL_SECONDS = 300  # 5 minutes

_cleanup_lock = threading.Lock()
_cleanup_thread: threading.Thread | None = None


def get_temp_max_age_seconds() -> int:
    return int(getattr(settings, "DOWNLOADER_TEMP_MAX_AGE_SECONDS", DEFAULT_STALE_MAX_AGE_SECONDS))


def cleanup_stale_temp_files(
    max_age_seconds: int | None = None,
    tmp_root: Path | None = None,
) -> int:
    """
    Delete abandoned ZynBox yt-dlp/ffmpeg temp directories or files older than
    `max_age_seconds` (default 15 minutes) so server disk space never fills up.
    Returns the number of entries removed.
    """
    cutoff = time.time() - (max_age_seconds if max_age_seconds is not None else get_temp_max_age_seconds())
    root = tmp_root or Path(tempfile.gettempdir())
    removed = 0

    try:
        for prefix in TEMP_PREFIXES:
            for entry in root.glob(f"{prefix}*"):
                try:
                    if entry.stat().st_mtime > cutoff:
                        continue
                    if entry.is_dir():
                        shutil.rmtree(entry, ignore_errors=True)
                    else:
                        entry.unlink(missing_ok=True)
                    removed += 1
                except OSError:
                    continue
    except OSError as exc:
        logger.warning("Failed scanning temp directory for cleanup: %s", exc)

    if removed:
        logger.info("Cleaned up %d stale ZynBox temporary media artifact(s) from %s.", removed, root)
    return removed


def _cleanup_loop(interval_seconds: int) -> None:
    while True:
        try:
            cleanup_stale_temp_files()
        except Exception as exc:
            logger.warning("Background temp cleanup sweep encountered error: %s", exc)
        time.sleep(interval_seconds)


def start_background_cleanup_daemon(interval_seconds: int = DEFAULT_SWEEP_INTERVAL_SECONDS) -> bool:
    """Start a single daemon thread per worker process to purge stale temp media every 5 minutes."""
    global _cleanup_thread
    with _cleanup_lock:
        if _cleanup_thread is not None and _cleanup_thread.is_alive():
            return False
        _cleanup_thread = threading.Thread(
            target=_cleanup_loop,
            args=(interval_seconds,),
            name="zynbox-temp-cleanup",
            daemon=True,
        )
        _cleanup_thread.start()
        return True
