from django.apps import AppConfig, apps


class HijackConfig(AppConfig):
    name = "hijack"
    verbose_name = "Hijack"

    def ready(self):
        from hijack import signals  # noqa: F401, PLC0415

        if apps.is_installed("django.contrib.admin"):
            from hijack import admin_log  # noqa: F401, PLC0415
