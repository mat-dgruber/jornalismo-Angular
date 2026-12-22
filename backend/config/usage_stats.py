import logging
import random
import threading
import time

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from google.api_core.exceptions import GoogleAPIError
from google.cloud import storage
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)

# Limits
DB_LIMIT_BYTES = 1024 * 1024 * 1024  # 1 GB
STORAGE_LIMIT_BYTES = 5 * 1024 * 1024 * 1024  # 5 GB

# Resilience parameters for GCS client
GCS_TIMEOUT_SECONDS = 5.0
GCS_MAX_RETRIES = 2
CB_FAILURE_THRESHOLD = 3
CB_RESET_SECONDS = 60.0

_cb_lock = threading.Lock()
_cb_state = {"failures": 0, "open_until": 0.0}


def _reset_circuit_breaker() -> None:
    with _cb_lock:
        _cb_state["failures"] = 0
        _cb_state["open_until"] = 0.0


def _is_circuit_open() -> bool:
    with _cb_lock:
        return time.monotonic() < _cb_state["open_until"]


def _record_cb_failure() -> None:
    with _cb_lock:
        _cb_state["failures"] += 1
        if _cb_state["failures"] >= CB_FAILURE_THRESHOLD:
            _cb_state["open_until"] = time.monotonic() + CB_RESET_SECONDS
            logger.warning(
                "GCS circuit breaker opened for %.0fs after %d consecutive failures.",
                CB_RESET_SECONDS,
                _cb_state["failures"],
            )


def _list_bucket_total_bytes(bucket_name: str) -> int:
    """List blobs with explicit timeout and selective retry with jitter."""
    last_error: Exception | None = None
    for attempt in range(GCS_MAX_RETRIES + 1):
        try:
            client = storage.Client()
            bucket = client.bucket(bucket_name)
            blobs = bucket.list_blobs(timeout=GCS_TIMEOUT_SECONDS)
            return sum(int(blob.size or 0) for blob in blobs)
        except GoogleAPIError as exc:
            last_error = exc
            if attempt >= GCS_MAX_RETRIES:
                break
            sleep_s = (0.2 * (2**attempt)) + random.uniform(0.0, 0.1)  # noqa: S311
            time.sleep(sleep_s)
    if last_error is not None:
        raise last_error
    return 0


def get_db_usage():
    """Returns the size of the current database in bytes."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_database_size(current_database());")
            row = cursor.fetchone()
            return row[0] if row else 0
    except Exception as e:
        logger.error("Error calculating database usage: %s", e)
        return 0


def get_storage_usage():
    """Returns the estimated size of the Firebase Storage bucket in bytes.

    Cached for 1 hour and protected by timeout, retry with jitter, and circuit breaker.
    """
    cache_key = "firebase_storage_usage_bytes"
    cached_usage = cache.get(cache_key)

    if cached_usage is not None:
        return cached_usage

    if _is_circuit_open():
        logger.warning("GCS circuit breaker open; returning 0 for storage usage.")
        return 0

    bucket_name = settings.GS_BUCKET_NAME
    if not bucket_name:
        logger.warning("GS_BUCKET_NAME not set. Returning 0 for storage usage.")
        return 0

    try:
        total_bytes = _list_bucket_total_bytes(bucket_name)
        _reset_circuit_breaker()
        cache.set(cache_key, total_bytes, 3600)
        return total_bytes
    except Exception as e:
        _record_cb_failure()
        logger.error("Error calculating storage usage: %s", e)
        return 0


class UsageStatsView(APIView):
    """API endpoint to retrieve current database and storage usage (admin only)."""

    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        db_usage = get_db_usage()
        storage_usage = get_storage_usage()

        return Response(
            {
                "database": {
                    "used_bytes": db_usage,
                    "limit_bytes": DB_LIMIT_BYTES,
                    "percentage": min((db_usage / DB_LIMIT_BYTES) * 100, 100),
                },
                "storage": {
                    "used_bytes": storage_usage,
                    "limit_bytes": STORAGE_LIMIT_BYTES,
                    "percentage": min((storage_usage / STORAGE_LIMIT_BYTES) * 100, 100),
                },
            }
        )
