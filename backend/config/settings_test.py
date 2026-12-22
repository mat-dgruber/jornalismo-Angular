import os
import tempfile

os.environ.setdefault("SECRET_KEY", "test-only-insecure-key")

from .settings import *

# Tests never touch the remote DB or real GCS bucket.
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
MEDIA_ROOT = tempfile.gettempdir()
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
