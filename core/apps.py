from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"

    def ready(self):
        # ربط إشارات إنشاء Profile/Subscription/NotificationPreference
        from . import signals  # noqa: F401

        from django.db.models.signals import post_migrate
        from .signals import ensure_management_groups
        post_migrate.connect(ensure_management_groups, sender=self, dispatch_uid="core.ensure_management_groups")
