from django.apps import AppConfig


class TrackerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tracker'

    def ready(self):
        import os
        if os.environ.get('VERCEL'):
            from django.core.management import call_command
            call_command('migrate', verbosity=0)
            return
        from . import scheduler
        scheduler.start()
