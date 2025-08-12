from django.db import models
from django.conf import settings
from report_incident.models import IncidentReport  # Import the IncidentReport from your incident_report app

class TaskAssignment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    report = models.OneToOneField(
        IncidentReport, on_delete=models.CASCADE, related_name='task_assignment'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='tasks_assigned'
    )
    priority_score = models.FloatField(default=0)
    assigned_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Task for Report {self.report.id} assigned to {self.assigned_to.email if self.assigned_to else 'None'}"
