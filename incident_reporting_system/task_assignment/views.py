import json
import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from report_incident.models import IncidentReport
from task_assignment.models import TaskAssignment
from users.models import CustomUser  # Assuming your CustomUser model is in the users app


from django.http import JsonResponse
from .models import TaskAssignment
from django.core.exceptions import ObjectDoesNotExist
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt  # Optional, only if you're testing without CSRF
def get_assigned_reports(request):
    """
    Fetch reports assigned to a specific user.
    You can optionally filter by status or priority.
    """
    assigned_to_user = request.GET.get('assigned_to')  # You can get the user ID from the query params

    if not assigned_to_user:
        return JsonResponse({"error": "assigned_to parameter is required"}, status=400)

    try:
        # Fetch all task assignments for a specific user
        tasks = TaskAssignment.objects.filter(assigned_to__id=assigned_to_user)
        
        # Serialize data for the response
        assigned_reports = []
        for task in tasks:
            assigned_reports.append({
                "task_id": task.id,
                "report_id": task.report.id,
                "assigned_to": task.assigned_to.email if task.assigned_to else "None",
                "status": task.status,
                "priority_score": task.priority_score,
                "assigned_at": task.assigned_at,
            })

        return JsonResponse({"assigned_reports": assigned_reports})

    except ObjectDoesNotExist:
        return JsonResponse({"error": "No tasks found for the provided user"}, status=404)  
    # --- Utility: Calculate Task Priority ---

# --- Auto-Assignment View ---
# @csrf_exempt
# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def auto_assign_tasks(request):
#     """
#     Auto-assign pending incident reports to available safety officials.

#     This view:
#       - Fetches pending IncidentReports with no handler.
#       - Computes a priority for each report.
#       - Finds the safety official with the fewest currently assigned pending tasks.
#       - Assigns the report to that official and creates a corresponding TaskAssignment.
    
#     Only users with administrative rights (e.g., admin or staff) can trigger this.
#     """
#     # For auto-assignment security, ensure only admin/staff can trigger.
#     if request.user.role not in ['Admin', 'Staff']:
#         return JsonResponse({'error': 'Unauthorized access'}, status=403)
    
#     pending_reports = IncidentReport.objects.filter(status='pending', handler__isnull=True)
#     if not pending_reports.exists():
#         return JsonResponse({'message': 'No pending reports to assign.'})
    
#     # Get available safety officials from the CustomUser model.
#     safety_officials = CustomUser.objects.filter(role='security_official')
#     if not safety_officials.exists():
#         return JsonResponse({'error': 'No available safety officials found.'}, status=400)
    
#     assignments = []
    
#     for report in pending_reports:
#         # Calculate priority score for each report.
#         priority = calculate_task_priority(report)
        
#         # Choose a safety official with the least number of pending tasks.
#         selected_official = None
#         min_tasks = None
#         for official in safety_officials:
#             # Count the assigned pending tasks.
#             task_count = official.tasks_assigned.filter(status='pending').count()
#             if min_tasks is None or task_count < min_tasks:
#                 min_tasks = task_count
#                 selected_official = official
        
#         if selected_official:
#             # Update the report with the chosen safety official.
#             report.handler = selected_official
#             report.status = 'in_review'  # Changing status to 'in_review'
#             report.save()
            
#             # Create a TaskAssignment record.
#             task_assignment = TaskAssignment.objects.create(
#                 report=report,
#                 assigned_to=selected_official,
#                 priority_score=priority,
#                 status='pending'
#             )
#             assignments.append({
#                 'report_id': report.id,
#                 'assigned_to': selected_official.email,
#                 'priority_score': priority,
#                 'assignment_id': task_assignment.id,
#             })
    
#     return JsonResponse({
#         'message': 'Tasks auto-assigned successfully.',
#         'assignments': assignments
#     })