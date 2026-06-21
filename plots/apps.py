# plots/apps.py

from django.apps import AppConfig


class PlotsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'plots'

    def ready(self):
        import plots.signals  # ← this line wires up the signals
