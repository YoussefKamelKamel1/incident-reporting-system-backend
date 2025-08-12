from django.db.models import Count, Avg
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response


from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.authentication import SessionAuthentication


from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.authentication import SessionAuthentication
from report_incident.models import IncidentReport
import matplotlib.pyplot as plt
import base64
from io import BytesIO
from report_incident.models import IncidentReport
from task_assignment.models import TaskAssignment

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
import base64
import datetime


# Chart generator
def generate_chart(labels, counts, title, xlabel):
    if not labels or not counts or all(c == 0 for c in counts):
        labels = ['A', 'B', 'C']
        counts = [10, 20, 15]

    fig, ax = plt.subplots(figsize=(10, 6), dpi=100)
    ax.bar(labels, counts, color="#4CAF50")
    ax.set_xlabel(xlabel)
    ax.set_ylabel('Count')
    ax.set_title(title)
    plt.tight_layout()

    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    chart_data = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close(fig)
    return chart_data


# Shared decorators for all views
AUTH_CLASSES = [JWTAuthentication, SessionAuthentication]
PERMISSIONS = [IsAuthenticated]


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def incident_type_distribution(request):
    data = IncidentReport.objects.values('incident_type').annotate(count=Count('id'))
    labels = [item['incident_type'] for item in data]
    counts = [item['count'] for item in data]
    return Response({
        'data': data,
        'chart': generate_chart(labels, counts, "Incident Type Distribution", "Incident Type")
    })


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def severity_distribution(request):
    data = IncidentReport.objects.values('severity').annotate(count=Count('id'))
    labels = [item['severity'] for item in data]
    counts = [item['count'] for item in data]
    return Response({
        'data': data,
        'chart': generate_chart(labels, counts, "Severity Distribution", "Severity Level")
    })


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def status_distribution(request):
    data = IncidentReport.objects.values('status').annotate(count=Count('id'))
    labels = [item['status'] for item in data]
    counts = [item['count'] for item in data]
    return Response({
        'data': data,
        'chart': generate_chart(labels, counts, "Status Distribution", "Status")
    })


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def score_averages(request):
    data = IncidentReport.objects.aggregate(
        avg_credibility=Avg('credibility_score'),
        avg_seriousness=Avg('serious_score')
    )
    return Response(data)


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def task_completion_rate(request):
    total = TaskAssignment.objects.count()
    completed = TaskAssignment.objects.filter(status='completed').count()
    rate = (completed / total * 100) if total else 0
    return Response({
        'total_tasks': total,
        'completed_tasks': completed,
        'completion_rate_percent': round(rate, 2)
    })


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def top_incident_types(request):
    data = IncidentReport.objects.values('incident_type').annotate(count=Count('id')).order_by('-count')[:5]
    return Response(data)


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def handler_performance(request):
    data = IncidentReport.objects.values('handler__email').annotate(count=Count('id')).order_by('-count')
    return Response([{
        'handler': d['handler__email'] or 'Unassigned',
        'reports_handled': d['count']
    } for d in data])


@api_view(['GET'])
@authentication_classes(AUTH_CLASSES)
@permission_classes(PERMISSIONS)
def assignment_load(request):
    data = TaskAssignment.objects.values('assigned_to__email').annotate(count=Count('id')).order_by('-count')
    return Response([{
        'user': d['assigned_to__email'] or 'Unassigned',
        'tasks_assigned': d['count']
    } for d in data])


# Admin dashboard view
from django.contrib.auth.decorators import login_required
from django.test import Client
from django.shortcuts import render

from django.shortcuts import render
import requests
from django.contrib.auth.decorators import login_required

@login_required
def dashboard_view(request):
    # Extract JWT token from request headers (usually passed by frontend)
    token = request.headers.get('Authorization', '').split('Bearer ')[-1]

    if not token:
        return render(request, "admin/analysis_dashboard.html", {"error": "Token missing or invalid"})

    # API endpoints
    endpoints = {
        "incident_type_distribution": "/api/analysis/incident_type_distribution/",
        "severity_distribution": "/api/analysis/severity_distribution/",
        "status_distribution": "/api/analysis/status_distribution/",
        "score_averages": "/api/analysis/score_averages/",
        "task_completion_rate": "/api/analysis/task_completion_rate/",
        "top_incident_types": "/api/analysis/top_incident_types/",
        "handler_performance": "/api/analysis/handler_performance/",
        "assignment_load": "/api/analysis/assignment_load/"
    }

    # Prepare the headers for JWT authentication
    headers = {
        "Authorization": f"Bearer {token}"
    }

    context_data = {}
    for name, path in endpoints.items():
        try:
            full_url = request.build_absolute_uri(path)
            response = requests.get(full_url, headers=headers)
            response.raise_for_status()
            context_data[name] = response.json()
        except Exception as e:
            context_data[name] = {"error": str(e)}

    return render(request, "admin/analysis_dashboard.html", context_data)

import json
import datetime

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from report_incident.models import IncidentReport
from task_assignment.models import TaskAssignment


@csrf_exempt
def refresh_scores(request):
    """
    Endpoint to refresh all score calculations in the database.
    """
    if request.method == "POST":
        try:
            # Recalculate scores for incidents
            incidents = IncidentReport.objects.all()
            for incident in incidents:
                incident.credibility_score = calculate_credibility_score(incident)
                incident.serious_score = calculate_seriousness_score(incident)
                incident.save()

            # Recalculate scores for tasks
            tasks = TaskAssignment.objects.all()
            for task in tasks:
                task.performance_score = calculate_task_performance(task)
                task.save()

            return JsonResponse({"message": "Scores refreshed successfully."}, status=200)
        except Exception as e:
            return JsonResponse({"error": f"Failed to refresh scores: {str(e)}"}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)


# ================== Score Calculation Logic ==================

def calculate_credibility_score(incident):
    """
    Calculate credibility score based on reporter role, student credibility,
    existing credibility, seriousness, and vote distribution.
    """
    student_cred = incident.reporter.credibility_score if incident.reporter and incident.reporter.role == 'student' else 100
    report_cred = incident.credibility_score or 50
    staff_cred = 100 if incident.reporter and incident.reporter.role in ['staff', 'security_official', 'admin'] else 0
    series_score = calculate_series_score(incident.severity, incident.submitted_at)

    # Votes
    votes = incident.votes or {"upvotes": [], "downvotes": []}
    upvotes = votes.get('upvotes', [])
    downvotes = votes.get('downvotes', [])
    total_votes = len(upvotes) + len(downvotes)

    vote_score = 50  # default
    if total_votes > 0:
        vote_score = int((len(upvotes) / total_votes) * 100)

    # Re-weighting with votes considered
    final_score = calculate_final_credibility(
        student_cred, report_cred, staff_cred, series_score, vote_score
    )
    return min(int(final_score), 100)


def calculate_seriousness_score(incident):
    """
    Calculate seriousness score based on severity and time passed.
    """
    return calculate_series_score(incident.severity, incident.submitted_at)


def calculate_task_performance(task):
    """
    Calculate performance score using just task priority if no time tracking is present.
    """
    if task.status == 'completed':
        priority = calculate_task_priority(task.report)
        return priority
    return 0


# ================== Helper Functions ==================

def calculate_final_credibility(student_cred, report_cred, staff_cred, series_score, vote_score, weights=(0.2, 0.2, 0.2, 0.2, 0.2)):
    """
    Final credibility score using weights including vote influence.
    """
    w1, w2, w3, w4, w5 = weights
    return w1 * student_cred + w2 * report_cred + w3 * staff_cred + w4 * series_score + w5 * vote_score


def calculate_series_score(severity, submitted_at):
    """
    Score combining severity and urgency (time since submission).
    """
    severity_map = {
        'critical': 100,
        'high': 75,
        'medium': 50,
        'low': 25
    }
    base_score = severity_map.get(severity.lower(), 50)

    now = datetime.datetime.utcnow()
    if submitted_at.tzinfo is not None:
        submitted_at = submitted_at.replace(tzinfo=None)
    hours_passed = (now - submitted_at).total_seconds() / 3600.0

    urgency_modifier = max(1.0, 5 - (hours_passed / 2))  # drops over time
    return base_score * urgency_modifier


def calculate_task_priority(report, weights=(0.5, 0.5)):
    """
    Calculate the task's priority using only credibility and urgency.
    """
    cred = report.credibility_score
    urgency = calculate_series_score(report.severity, report.submitted_at)
    return weights[0] * cred + weights[1] * urgency
