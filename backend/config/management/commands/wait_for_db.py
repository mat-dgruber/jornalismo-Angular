"""Django command to wait for the database to be available with bounded retries."""

import time

from django.core.management.base import BaseCommand, CommandError
from django.db.utils import OperationalError
from psycopg import OperationalError as PsycopgOpError

MAX_RETRIES = 30
INITIAL_BACKOFF_SECONDS = 0.5
MAX_BACKOFF_SECONDS = 5.0


class Command(BaseCommand):
    """Django command to wait for database with exponential backoff."""

    def handle(self, *args, **options):
        """Entrypoint for command."""
        self.stdout.write("Waiting for database...")
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                self.check(databases=["default"])
                self.stdout.write(self.style.SUCCESS("Database available!"))
                return
            except (PsycopgOpError, OperationalError):
                if attempt >= MAX_RETRIES:
                    raise CommandError(
                        f"Database unavailable after {MAX_RETRIES} attempts."
                    ) from None
                delay = min(
                    INITIAL_BACKOFF_SECONDS * (2 ** (attempt - 1)),
                    MAX_BACKOFF_SECONDS,
                )
                self.stdout.write(
                    f"Database unavailable (attempt {attempt}/{MAX_RETRIES}), retrying in {delay:.1f}s..."
                )
                time.sleep(delay)
