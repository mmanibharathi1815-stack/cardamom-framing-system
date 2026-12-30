"""MySQL backend that also works with the MariaDB 10.4 shipped with XAMPP.

Django 5.1+ refuses to connect to MariaDB older than 10.5. XAMPP still bundles
10.4.x, so this wrapper:

* logs a warning instead of raising on the version check, and
* disables INSERT ... RETURNING, which MariaDB only supports from 10.5.

On MySQL 8 or MariaDB 10.5+ it behaves exactly like Django's own backend.
"""
import logging

from django.db.backends.mysql.base import DatabaseWrapper as MySQLDatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures as MySQLDatabaseFeatures
from django.db.utils import NotSupportedError
from django.utils.functional import cached_property

logger = logging.getLogger(__name__)


class DatabaseFeatures(MySQLDatabaseFeatures):
    @cached_property
    def can_return_columns_from_insert(self):
        return self.connection.mysql_is_mariadb and self.connection.mysql_version >= (10, 5)


class DatabaseWrapper(MySQLDatabaseWrapper):
    features_class = DatabaseFeatures

    def check_database_version_supported(self):
        try:
            super().check_database_version_supported()
        except NotSupportedError as exc:
            logger.warning("Continuing in compatibility mode: %s", exc)
