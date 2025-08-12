import os
import json
import datetime

from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import IncidentReport

from django.conf import settings


# ========= Helper Functions for Advanced Algorithms =========
def calculate_final_credibility(student_cred, report_cred, staff_cred, series_score, weights=(0.3, 0.3, 0.2, 0.2)):
    """
    Weighted Credibility Score Calculation:
    C_final = w1 * C_student + w2 * C_report + w3 * C_staff + w4 * series_score
    """
    w1, w2, w3, w4 = weights
    return w1 * student_cred + w2 * report_cred + w3 * staff_cred + w4 * series_score

def calculate_series_score(incident_severity, submitted_at):
    """
    Series Score (Urgency) Adjustment based on severity and time elapsed.
    """
    severity_map = {
        'critical': 100,
        'high': 75,
        'medium': 50,
        'low': 25
    }
    base_score = severity_map.get(incident_severity.lower(), 50)
    
    now = datetime.datetime.utcnow()
    if submitted_at.tzinfo is not None:
        submitted_at = submitted_at.replace(tzinfo=None)
    hours_passed = (now - submitted_at).total_seconds() / 3600.0

    urgency_modifier = max(1.0, 5 - (hours_passed / 2))
    return base_score * urgency_modifier

def update_user_reputation(user, vote_change = 0):
    """
    Adjust a user's credibility score based on a vote change.
    """
    new_cred = user.credibility_score + vote_change
    user.credibility_score = max(0, min(new_cred, 100))
    user.save()
    return user.credibility_score

def update_dynamic_credibility(user):
    """
    Update a user's credibility score based on the average credibility of their submitted reports.
    """
    reports = user.reports_submitted.all()
    if reports.exists():
        avg = sum([r.credibility_score for r in reports]) / reports.count()
        user.credibility_score = avg
        user.save()
    return user.credibility_score

def finalize_report_credibility(report):
    """
    Calculate and set the final credibility score of a report.
    """
    student_cred = report.reporter.credibility_score if report.reporter.role == 'student' else 100
    report_cred = report.credibility_score or 0
    staff_cred = 100 if report.reporter.role in ['staff', 'security_official', 'admin'] else 0
    series_score = calculate_series_score(report.severity, report.submitted_at)
    
    final_score = calculate_final_credibility(student_cred, report_cred, staff_cred, series_score)
    report.credibility_score = int(final_score) if final_score <= 100 else 100
    report.save()
    return report.credibility_score

def calculate_task_priority(report, weights=(0.5, 0.5), time_factor=0):
    """
    Calculate the task's priority.
    """
    cred = report.credibility_score
    urgency = calculate_series_score(report.severity, report.submitted_at)
    priority = weights[0] * cred + weights[1] * urgency + time_factor
    return priority

# ========= Utility functions for role checks =========
def is_report_submitter(user):
    return user.role in ['student', 'staff', 'admin' , 'security_official']

def is_report_handler(user):
    return user.role in ['security_official', 'admin']


@csrf_exempt
def ai_verification(request):
    """
    AI-verifies a report. Takes report_id, runs the LLM,
    persists the AI verdict, then re-calculates:
      1) the report’s final credibility
      2) the report’s priority
      3) the reporter’s overall credibility
    """
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=405)

    payload = json.loads(request.body.decode("utf-8"))
    report_id = payload.get("report_id")
    if not report_id:
        return JsonResponse({"error": "Missing report_id"}, status=400)

    # 1. Load the IncidentReport instance
    report = get_object_or_404(IncidentReport, id=report_id)

    # 2. Prepare the prompt for the LLM
    prompt = f"""
    You are a safety auditor.
    Review the following report and assess whether it's valid, complete, and makes sense.

    Title: {report.title}
    Description: {report.description}
    Severity: {report.severity}
    Location: {report.location}
    Reporter Role: {report.reporter.role}
    """

    # 3. Call the LLM
    try:
        resp = settings.OPENROUTER_CLIENT.chat.completions.create(
            model="qwen/qwen2.5-72b-instruct",
            messages=[{"role": "user", "content": prompt}]
        )
        result = json.loads(resp.choices[0].message.content.strip())
    except Exception as e:
        return JsonResponse({
            "accepted": False,
            "feedback": f"Verification failed: {str(e)}",
            "confidence": 0.0
        }, status=500)

    # 4. Persist the AI verdict on the report
    report.ai_accepted   = result.get("accepted", False)
    report.ai_feedback   = result.get("feedback", "")
    report.ai_confidence = result.get("confidence", 0.0)
    report.save()

    # 5. Recalculate the report’s credibility and save
    finalize_report_credibility(report)

    # 6. Recalculate the report’s priority and save
    priority = calculate_task_priority(report)
    report.priority = priority
    report.save()

    # 7. Update the reporter’s overall credibility based on all their reports
    update_dynamic_credibility(report.reporter)

    # 8. Return everything back, including the reporter’s new score
    return JsonResponse({
        **result,
        "credibility_score": report.credibility_score,
        "priority": priority,
        "reporter_credibility": report.reporter.credibility_score
    })