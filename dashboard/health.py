"""System checks shared by the /health/ page and `manage.py check_system`."""
import platform
import sys
from dataclasses import dataclass

import django
from django.conf import settings
from django.contrib.staticfiles import finders
from django.db import connections
from django.db.models import Q

OK, WARN, FAIL = "ok", "warn", "fail"
STATUS_LABELS = {OK: "OK", WARN: "Warning", FAIL: "Failed"}
OVERALL_LABELS = {
    OK: "All systems operational",
    WARN: "Running with warnings",
    FAIL: "Action required",
}
SETUP_HINT = "Run: python manage.py setup_system"


@dataclass
class Check:
    name: str
    status: str
    detail: str = ""
    hint: str = ""

    @property
    def status_label(self):
        return STATUS_LABELS[self.status]

    def as_dict(self, details=True):
        data = {"name": self.name, "status": self.status}
        if details:
            data.update(detail=self.detail, hint=self.hint)
        return data


def db_settings():
    conf = settings.DATABASES["default"]
    return {
        "host": conf.get("HOST") or "127.0.0.1",
        "port": int(conf.get("PORT") or 3306),
        "user": conf.get("USER") or "root",
        "password": conf.get("PASSWORD") or "",
        "name": conf.get("NAME") or "",
    }


def server_connection():
    """Connect to the MySQL server without selecting a database."""
    import MySQLdb

    db = db_settings()
    return MySQLdb.connect(
        host=db["host"],
        port=db["port"],
        user=db["user"],
        password=db["password"],
        connect_timeout=3,
        charset="utf8mb4",
    )


def database_exists(conn, name):
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = %s", [name])
    return cur.fetchone() is not None


def _fmt(version):
    return ".".join(str(part) for part in version)


# --- individual checks -------------------------------------------------------

def check_python():
    if sys.version_info >= (3, 10):
        return Check("Python", OK, platform.python_version())
    return Check("Python", FAIL, platform.python_version(), "Install Python 3.10 or newer.")


def check_django():
    return Check("Django", OK, django.get_version())


def check_driver():
    try:
        import MySQLdb
    except ImportError:
        return Check("MySQL driver", FAIL, "mysqlclient is not installed", "Run: pip install -r requirements.txt")
    return Check("MySQL driver", OK, f"mysqlclient {_fmt(MySQLdb.version_info[:3])}")


def check_server():
    """Returns (Check, database_exists)."""
    db = db_settings()
    where = f"{db['host']}:{db['port']}"
    try:
        conn = server_connection()
    except Exception as exc:
        return Check(
            "Database server",
            FAIL,
            f"Cannot connect to {where} as '{db['user']}': {exc}",
            "Start MySQL in the XAMPP Control Panel, then check DB_HOST, DB_PORT, DB_USER and DB_PASSWORD.",
        ), False
    try:
        cur = conn.cursor()
        cur.execute("SELECT VERSION()")
        version = cur.fetchone()[0]
        exists = database_exists(conn, db["name"])
    finally:
        conn.close()
    kind = "MariaDB" if "mariadb" in version.lower() else "MySQL"
    return Check("Database server", OK, f"{kind} {version.split('-')[0]} at {where}"), exists


def check_database(exists):
    name = db_settings()["name"]
    if not exists:
        return Check("Database", FAIL, f"Database '{name}' does not exist", SETUP_HINT)
    try:
        with connections["default"].cursor() as cur:
            cur.execute("SELECT @@character_set_database")
            charset = cur.fetchone()[0]
    except Exception as exc:
        return Check("Database", FAIL, f"Cannot open '{name}': {exc}", "Check that DB_USER can access this database.")
    if charset != "utf8mb4":
        return Check(
            "Database",
            WARN,
            f"'{name}' uses the {charset} character set",
            "Recreate the database with CHARACTER SET utf8mb4 for full Unicode support (e.g. the rupee sign).",
        )
    return Check("Database", OK, f"'{name}' connected ({charset})")


def check_version_support():
    conn = connections["default"]
    kind = "MariaDB" if conn.mysql_is_mariadb else "MySQL"
    current = conn.mysql_version
    minimum = conn.features.minimum_database_version
    if minimum and current < minimum:
        return Check(
            "Server version support",
            WARN,
            f"{kind} {_fmt(current)} is older than Django {django.get_version()}'s minimum "
            f"({kind} {_fmt(minimum)}). Running in compatibility mode.",
            f"Core features work. Upgrade to {kind} {_fmt(minimum)}+ when possible.",
        )
    return Check("Server version support", OK, f"{kind} {_fmt(current)} (minimum {_fmt(minimum)})")


def check_migrations():
    from django.db.migrations.executor import MigrationExecutor

    try:
        executor = MigrationExecutor(connections["default"])
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
    except Exception as exc:
        return Check("Migrations", FAIL, str(exc), SETUP_HINT)
    if plan:
        apps = ", ".join(sorted({migration.app_label for migration, _ in plan}))
        return Check("Migrations", FAIL, f"{len(plan)} pending ({apps})", SETUP_HINT)
    return Check("Migrations", OK, "All migrations applied")


def check_owner():
    from django.contrib.auth import get_user_model

    user_model = get_user_model()
    count = user_model.objects.filter(is_active=True).filter(Q(role="owner") | Q(is_superuser=True)).count()
    if not count:
        return Check("Owner account", FAIL, "No active owner (super admin) account", SETUP_HINT)
    return Check("Owner account", OK, f"{count} active owner account{'s' if count != 1 else ''}")


def check_static():
    missing = [path for path in ("css/app.css", "js/app.js") if not finders.find(path)]
    if missing:
        return Check("Static files", FAIL, f"Missing: {', '.join(missing)}", "Restore the static/ folder from git.")
    return Check("Static files", OK, "CSS and JavaScript found")


# --- runner ------------------------------------------------------------------

def _skipped(*names):
    return [Check(name, FAIL, "Skipped because an earlier check failed") for name in names]


def run_checks():
    checks = [check_python(), check_django()]
    db_checks = ["Database server", "Database", "Server version support", "Migrations", "Owner account"]

    driver = check_driver()
    checks.append(driver)
    if driver.status == FAIL:
        return checks + _skipped(*db_checks) + [check_static()]

    server, exists = check_server()
    checks.append(server)
    if server.status == FAIL:
        return checks + _skipped(*db_checks[1:]) + [check_static()]

    database = check_database(exists)
    checks.append(database)
    if database.status == FAIL:
        return checks + _skipped(*db_checks[2:]) + [check_static()]

    checks.append(check_version_support())
    migrations = check_migrations()
    checks.append(migrations)
    checks.append(check_owner() if migrations.status != FAIL else _skipped("Owner account")[0])
    checks.append(check_static())
    return checks


def overall_status(checks):
    statuses = {check.status for check in checks}
    if FAIL in statuses:
        return FAIL
    if WARN in statuses:
        return WARN
    return OK
