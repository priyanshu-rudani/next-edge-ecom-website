from django.apps import AppConfig
from django.db.models.signals import post_migrate


class AccountsConfig(AppConfig):
    name = "apps.accounts"

    def ready(self):
        from .seeding import handle_post_migrate

        post_migrate.connect(
            handle_post_migrate,
            sender=self,
            dispatch_uid="apps.accounts.seed_permissions_and_groups",
        )
