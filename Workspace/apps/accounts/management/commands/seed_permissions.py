from django.core.management.base import BaseCommand
from django.db import DEFAULT_DB_ALIAS

from apps.accounts.seeding import seed_permissions_and_groups


class Command(BaseCommand):
    help = "Idempotently seed custom permissions and groups."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sync",
            action="store_true",
            help="Replace each managed group's permissions with the exact declared set.",
        )
        parser.add_argument(
            "--prune-permissions",
            action="store_true",
            help=(
                "Remove custom permissions no longer declared in permission_settings.py "
                "(preserves Django built-in model permissions)."
            ),
        )
        parser.add_argument(
            "--database",
            default=DEFAULT_DB_ALIAS,
            help="Target database alias (default: default).",
        )

    def handle(self, *args, **options):
        result = seed_permissions_and_groups(
            sync_groups=options["sync"],
            prune_permissions=options["prune_permissions"],
            using=options["database"],
        )
        msg = (
            f"Seeded {len(result.permissions)} permission(s) and "
            f"{len(result.groups)} group(s)."
        )
        if options["prune_permissions"]:
            msg += f" Pruned {len(result.pruned_permissions)} stale custom permission(s)."
        self.stdout.write(self.style.SUCCESS(msg))
