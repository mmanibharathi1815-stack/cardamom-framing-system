from django.core.management.base import BaseCommand

from dashboard.health import FAIL, OK, OVERALL_LABELS, WARN, overall_status, run_checks


class Command(BaseCommand):
    help = "Check Python, Django, MySQL, the database, migrations and the owner account before running the app."
    requires_system_checks = []

    def handle(self, *args, **options):
        checks = run_checks()
        styles = {OK: self.style.SUCCESS, WARN: self.style.WARNING, FAIL: self.style.ERROR}
        width = max(len(check.name) for check in checks)

        self.stdout.write(self.style.MIGRATE_HEADING("Cardamom Farm Manager - system check"))
        for check in checks:
            tag = styles[check.status](f"[{check.status_label.upper():^7}]")
            self.stdout.write(f"  {tag} {check.name.ljust(width)}  {check.detail}")
            if check.hint and check.status != OK:
                self.stdout.write(f"  {' ' * 9} {' ' * width}  -> {check.hint}")

        overall = overall_status(checks)
        self.stdout.write("")
        self.stdout.write(styles[overall](OVERALL_LABELS[overall]))
        if overall == FAIL:
            raise SystemExit(1)
