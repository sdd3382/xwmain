from django.apps import AppConfig
import os
import sys


class InferenceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.inference'

    def ready(self):
        # Avoid duplicate worker in Django autoreload parent process.
        if 'runserver' in sys.argv and os.environ.get('RUN_MAIN') != 'true':
            return
        from . import task_queue
        task_queue.start_worker()
