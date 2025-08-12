# report_incident/utils.py

from .models import IncidentReport, TaskAssignment
from users.models import CustomUser
#from .views import calculate_task_priority  # Assuming you have this
import json
import datetime
def auto_assign_all_pending():
    assignments = []

    # Only reports that are truly pending and unassigned
    pending_reports = IncidentReport.objects.filter(status='pending', handler__isnull=True)
    if not pending_reports.exists():
        return assignments

    # Match your CustomUser.role value
    safety_officials = CustomUser.objects.filter(role='security_official')
    if not safety_officials.exists():
        return assignments

    for report in pending_reports:
        priority = calculate_task_priority(report)

        # Find the official with the fewest pending TaskAssignment
        selected_official = None
        min_tasks = None
        for official in safety_officials:
            task_count = official.tasks_assigned.filter(status='pending').count()
            if min_tasks is None or task_count < min_tasks:
                min_tasks = task_count
                selected_official = official

        if selected_official:
            report.handler = selected_official
            report.status = 'in_review'
            report.save()

            task_assignment = TaskAssignment.objects.create(
                report=report,
                assigned_to=selected_official,
                priority_score=priority,
                status='pending'
            )

            assignments.append({
                'report_id': report.id,
                'assigned_to': selected_official.email,
                'priority_score': priority,
                'assignment_id': task_assignment.id,
            })

    return assignments


def calculate_task_priority(report, weights=(0.5, 0.5), time_factor=0):
    """
    Compute a task priority as:
    Assigned_Task_Priority = w1 * credibility_score + w2 * series_score + time_factor

    For series_score, we compute:
      - A base score based on severity (critical, high, medium, low)
      - An urgency modifier that decreases with the time elapsed since the report was submitted
    """
    # Use the report's current credibility score.
    cred = report.credibility_score

    # Map severity to a base series score (adjust as needed)
    severity_map = {
        'critical': 100,
        'high': 75,
        'medium': 50,
        'low': 25,
    }
    base_score = severity_map.get(report.severity.lower(), 50)
    
    # Calculate hours passed since report submission.
    now = datetime.datetime.utcnow()
    submitted_at = report.submitted_at.replace(tzinfo=None) if report.submitted_at.tzinfo else report.submitted_at
    hours_passed = (now - submitted_at).total_seconds() / 3600.0

    # Urgency modifier: newer reports are prioritized more.
    urgency_modifier = max(1.0, 5 - (hours_passed / 2))
    series_score = base_score * urgency_modifier

    # Compute overall priority.
    priority = weights[0] * cred + weights[1] * series_score + time_factor
    return priority