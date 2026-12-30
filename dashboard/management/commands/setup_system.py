import os
import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from dashboard.health import database_exists, server_connection

DEFAULT_USERNAME = "owner"
DEFAULT_PASSWORD = "Cardamom@123"
DEFAULT_FULL_NAME = "Farm Owner"


class Command(BaseCommand):
    help = (
        "First-time setup: create the MySQL database, apply migrations and seed the "
        "owner (super admin) account, then run the system check. Safe to run again."
    )
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument("--username", default=os.environ.get("OWNER_USERNAME", DEFAULT_USERNAME))
        parser.add_argument("--password", default=os.environ.get("OWNER_PASSWORD", DEFAULT_PASSWORD))
        parser.add_argument("--full-name", default=os.environ.get("OWNER_FULL_NAME", DEFAULT_FULL_NAME))
        parser.add_argument("--email", default=os.environ.get("OWNER_EMAIL", ""))

    def handle(self, *args, **options):
        self._step(1, "Database")
        self.create_database()

        self._step(2, "Migrations")
        call_command("migrate", interactive=False, verbosity=1)

        self._step(3, "Owner (super admin) account")
        self.seed_owner(options)

        self._step(4, "System check")
        call_command("check_system")

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Setup complete. Start the app with: python manage.py runserver"))

    def _step(self, number, title):
        self.stdout.write("")
        self.stdout.write(self.style.MIGRATE_HEADING(f"[{number}/4] {title}"))

    def create_database(self):
        name = settings.DATABASES["default"]["NAME"]
        if not re.fullmatch(r"[A-Za-z0-9_]+", name or ""):
            raise CommandError(f"Database name {name!r} may only contain letters, digits and underscores.")
        try:
            conn = server_connection()
        except ImportError:
            raise CommandError("mysqlclient is not installed. Run: pip install -r requirements.txt")
        except Exception as exc:
            raise CommandError(
                f"Cannot connect to MySQL: {exc}\n"
                "Start MySQL in the XAMPP Control Panel and check DB_HOST, DB_PORT, DB_USER and DB_PASSWORD."
            )
        try:
            if database_exists(conn, name):
                self.stdout.write(f"  Database '{name}' already exists.")
                return
            # Identifiers can't be query parameters; the name is validated above.
            conn.cursor().execute(
                f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            self.stdout.write(self.style.SUCCESS(f"  Created database '{name}' (utf8mb4)."))
        finally:
            conn.close()

    def seed_owner(self, options):
        user_model = get_user_model()
        owner = user_model.objects.filter(Q(role="owner") | Q(is_superuser=True)).order_by("pk").first()
        if owner:
            self.stdout.write(f"  Owner account already exists ('{owner.username}'). Nothing to seed.")
            return

        username, password = options["username"], options["password"]
        if user_model.objects.filter(username__iexact=username).exists():
            raise CommandError(f"Username '{username}' is taken by a non-owner account. Pass --username.")

        user_model.objects.create_superuser(
            username=username,
            email=options["email"],
            password=password,
            full_name=options["full_name"],
        )
        self.stdout.write(self.style.SUCCESS("  Owner account created."))
        self.stdout.write(f"    Username: {username}")
        self.stdout.write(f"    Password: {password}")
        if password == DEFAULT_PASSWORD:
            self.stdout.write(self.style.WARNING(
                "  This is the default password. Change it after signing in (Settings > Change password)."
            ))
