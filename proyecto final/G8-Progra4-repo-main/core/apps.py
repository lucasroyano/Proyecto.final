from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = 'core'
    verbose_name = 'Tienda'

    def ready(self):
        import core.signals
