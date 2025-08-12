from django.db import models

class DashboardHook(models.Model):
    class Meta:
        verbose_name = "Analytics Dashboard"
        verbose_name_plural = "📊 Analytics Dashboard"
        managed = False  # This prevents Django from trying to create a table for this model.
