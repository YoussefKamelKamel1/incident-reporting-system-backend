from django.apps import AppConfig


class ReportIncidentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'report_incident'



    def ready(self):
        # This makes sure the signals are loaded when the app is ready
        import report_incident.signals
