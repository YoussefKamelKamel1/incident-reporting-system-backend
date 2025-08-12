# report_incident/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import IncidentReport
from task_assignment.utils import auto_assign_all_pending  # or a version that works on a single report

@receiver(post_save, sender=IncidentReport)
def handle_auto_assignment(sender, instance, created, **kwargs):
    print("🛰️ Signal triggered: IncidentReport saved.")
    if created and instance.handler is None and instance.status == 'pending':
        print("🚀 Running auto-assign logic...")
        try:
            auto_assign_all_pending()
        except Exception as e:
            print(f"❌ Auto-assignment failed: {e}")

