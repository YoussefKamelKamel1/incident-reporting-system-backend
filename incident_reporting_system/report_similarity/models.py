from django.db import models
from report_incident.models import IncidentReport  # adjust the import if your app is named differently

class ReportEmbedding(models.Model):
    report = models.OneToOneField(
        IncidentReport, 
        on_delete=models.CASCADE, 
        related_name='similarity_embedding'
    )
    # Store embedding as a JSON field (available in Django 3.1+ for SQLite)
    embedding = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"Embedding for Report: {self.report.title}"
