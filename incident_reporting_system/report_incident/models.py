from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

from django.db import models
from django.conf import settings


from django.db import models
from django.conf import settings

class IncidentReport(models.Model):
    INCIDENT_TYPE_CHOICES = [
        ('security', 'Security'),
        ('safety', 'Safety'),
        ('medical', 'Medical'),
        ('environmental', 'Environmental'),
        ('technology', 'Technology'),
        ('behavioral', 'Behavioral'),
        ('transportation', 'Transportation'),
        ('facility', 'Facility and Infrastructure'),
        ('operational', 'Operational'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_review', 'In Review'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reports_submitted'
    )
    handler = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports_handled'
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    incident_type = models.CharField(max_length=50, choices=INCIDENT_TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='low')
    is_anonymous = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    credibility_score = models.PositiveSmallIntegerField(default=0)
    serious_score = models.PositiveSmallIntegerField(default=0)
    attachment = models.FileField(upload_to='incident_attachments/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.title} ({self.status})"

    class Meta:
        ordering = ['-submitted_at']


class ReportComment(models.Model):
    report = models.ForeignKey(IncidentReport, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    edited_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Comment by {self.user} on {self.report.title}"

class ReportVote(models.Model):
    report = models.ForeignKey(IncidentReport, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    vote_type = models.CharField(max_length=10, choices=[('upvote', 'Upvote'), ('downvote', 'Downvote')])
    voted_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('report', 'user')  # Prevent duplicate votes by the same user

class AIVerification(models.Model):
    VERDICT_CHOICES = [
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    submission = models.ForeignKey(IncidentReport, on_delete=models.CASCADE, related_name='ai_verification')
    verdict = models.CharField(max_length=10, choices=VERDICT_CHOICES)
    feedback = models.TextField(help_text="AI's reasoning or explanation.")
    confidence_score = models.FloatField(help_text="AI confidence score between 0.0 and 1.0")
    model_version = models.CharField(max_length=50, help_text="AI model version or name")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AI Verdict for Report {self.submission.id} - {self.verdict} ({self.confidence_score})"

class HumanReview(models.Model):
    ai_verification = models.OneToOneField(AIVerification, on_delete=models.CASCADE, related_name='human_review')
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    verdict = models.CharField(max_length=10, choices=AIVerification.VERDICT_CHOICES)
    feedback = models.TextField()
    reviewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Human Review for {self.ai_verification.submission.title}"

class Location(models.Model):
    report = models.OneToOneField('IncidentReport', on_delete=models.CASCADE, related_name='location')
    x = models.FloatField(help_text="X coordinate on the campus map")
    y = models.FloatField(help_text="Y coordinate on the campus map")
    description = models.CharField(max_length=255, help_text="Human-readable location description" , blank=True)

    def __str__(self):
        return f"{self.description} (x: {self.x}, y: {self.y})"

# In report_incident/models.py
def default_location():
    return "Unknown"

def default_votes():
    return 0
