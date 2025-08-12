import os
import os
import json
import traceback
import base64
import datetime
import requests

#from django.conf import settings
from django.conf import settings 
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import IncidentReport, Location, ReportComment, ReportVote
from users.models import CustomUser
from task_assignment.models import TaskAssignment
from task_assignment.utils import auto_assign_all_pending

from .utils import (
    finalize_report_credibility,
    update_user_reputation,
    update_dynamic_credibility,
    calculate_final_credibility,
    calculate_series_score,
    is_report_submitter,
    is_report_handler,
    calculate_task_priority,
)

# ========= Views =========


from django.db import transaction
import json
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import status
#from django.conf import settings
from .models import IncidentReport, AIVerification, Location
from .utils import is_report_submitter, finalize_report_credibility, calculate_task_priority, update_dynamic_credibility
from rest_framework_simplejwt.authentication import JWTAuthentication
from ai.utils import image_captioning
from django.conf import settings
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
import json
import re
'''
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def submit_report(request):
    if not is_report_submitter(request.user):
        return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

    data = request.data
    try:
        with transaction.atomic():
            # 1) Create the report
            report = IncidentReport.objects.create(
                reporter=request.user,
                title=data.get('title'),
                description=data.get('description'),
                incident_type=data.get('incident_type'),
                severity=data.get('severity'),
                is_anonymous=(data.get('is_anonymous') == "true"),
                status='in_review'
            )

            # 2) Optional attachment handling
            attachment_description = "No attachment provided."
            attachment_title = ""
            attachment_type = ""

            if request.FILES.get('attachment'):
                report.attachment = request.FILES['attachment']
                report.save()

                # Call image_captioning using the saved attachment path
                caption_result_raw = image_captioning(report.attachment.path)
                try:
                    caption_result = json.loads(caption_result_raw)
                    attachment_description = caption_result.get('description', '')
                    attachment_title = caption_result.get('title', '')
                    attachment_type = caption_result.get('type', '')
                except json.JSONDecodeError:
                    attachment_description = "Unable to parse image caption."
                    attachment_title = ""
                    attachment_type = ""

            # 3) Optional location handling
            loc_raw = data.get('location')
            if loc_raw:
                try:
                    loc = json.loads(loc_raw)
                    Location.objects.create(
                        report=report,
                        x=loc.get('x', 0),
                        y=loc.get('y', 0),
                        description=loc.get('description', '')
                    )
                except json.JSONDecodeError:
                    pass  # Ignore invalid location input

            # 4) Run the AI verification
            prompt = (
                "You are a safety auditor.\n"
                "Review the following report and assess whether it's valid, complete, and makes sense.\n\n"
                f"Title: {report.title}\n"
                f"Description: {report.description}\n"
                f"Severity: {report.severity}\n"
                f"Location: {getattr(report, 'location', 'N/A')}\n"
                f"Reporter Role: {getattr(report.reporter, 'role', 'N/A')}\n"
                f"Attachment Description: {attachment_description}\n"
                f"Attachment Title: {attachment_title}\n"
                f"Attachment Type: {attachment_type}\n\n"
                "Respond only with a JSON object with the following keys:\n"
                "- \"accepted\" (true/false)\n"
                "- \"feedback\" (string)\n"
                "- \"confidence\" (0.0 to 1.0)\n"
            )
            try:
                resp = settings.OPENROUTER_CLIENT.chat.completions.create(
                    model="qwen/qwen2.5-vl-72b-instruct:free",
                    messages=[{"role": "user", "content": prompt}]
                )
                raw_content = resp.choices[0].message.content
                if isinstance(raw_content, bytes):
                    message_content = raw_content.decode('utf-8', errors='replace').strip()
                else:
                    message_content = raw_content.strip()

                if not message_content:
                    raise ValueError("Empty AI response.")

                # Use regex to capture JSON inside the response
                json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                if json_match:
                    json_str = json_match.group()
                    ai_result = json.loads(json_str)
                else:
                    raise ValueError(f"No valid JSON found in AI response: {message_content}")
            except Exception as e:
                ai_result = {
                    "accepted": False,
                    "feedback": f"AI verification error: {str(e)}",
                    "confidence": 0.0,
                }

            # 5) Create AI Verification record
            ai_verification = AIVerification.objects.create(
                submission=report,
                verdict='accepted' if ai_result.get("accepted", False) else 'rejected',
                feedback=ai_result.get("feedback", ""),
                confidence_score=ai_result.get("confidence", 0.0),
                model_version="qwen/qwen2.5-vl-72b-instruct:free"
            )

            # 6) Finalize credibility & priority
            finalize_report_credibility(report)
            report.priority = calculate_task_priority(report)
            report.save()

            # 7) Update reporter’s overall credibility
            update_dynamic_credibility(request.user)

        # 8) Return final response
        return Response({
            'message': 'Report submitted successfully',
            'report_id': report.id,
            'ai_accepted': ai_verification.verdict,
            'ai_feedback': ai_verification.feedback,
            'ai_confidence': ai_verification.confidence_score,
            'credibility_score': report.credibility_score,
            'priority': report.priority,
            'reporter_credibility': request.user.credibility_score
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
            {'error': f"An error occurred: {str(e)}"},
            status=status.HTTP_400_BAD_REQUEST
        )
'''


from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
import json

from ai.utils import ai_verification_util  # Import the utility function

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def submit_report(request):
    if not is_report_submitter(request.user):
        return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

    data = request.data
    try:
        with transaction.atomic():
            # 1) Create the report
            report = IncidentReport.objects.create(
                reporter=request.user,
                title=data.get('title'),
                description=data.get('description'),
                incident_type=data.get('incident_type'),
                severity=data.get('severity'),
                is_anonymous=(data.get('is_anonymous') == "true"),
                status='in_review'
            )

            # 2) Optional attachment handling
            attachment_description = "No attachment provided."
            attachment_title = ""
            attachment_type = ""

            if request.FILES.get('attachment'):
                report.attachment = request.FILES['attachment']
                report.save()

                # Call image_captioning using the saved attachment path
                caption_result_raw = image_captioning(report.attachment.path)
                try:
                    caption_result = json.loads(caption_result_raw)
                    attachment_description = caption_result.get('description', 'No description available.')
                    attachment_title = caption_result.get('title', 'Untitled')
                    attachment_type = caption_result.get('type', 'Unknown')
                except json.JSONDecodeError:
                    attachment_description = "Unable to parse image caption."
                    attachment_title = "Error"
                    attachment_type = "Unknown"

            # 3) AI Verification Step
            ai_verification = ai_verification_util(report, attachment_description, attachment_title, attachment_type)

            # 4) Finalize credibility & priority
            finalize_report_credibility(report)
            report.priority = calculate_task_priority(report)
            report.save()

            # 5) Update reporter’s overall credibility
            update_dynamic_credibility(request.user)

        # 6) Return final response
        response_data = {
            'message': 'Report submitted successfully',
            'report_id': report.id,
            'credibility_score': report.credibility_score,
            'priority': report.priority,
            'reporter_credibility': request.user.credibility_score,
        }

        # Add AI verification results to the response if available
        if isinstance(ai_verification, AIVerification):
            response_data.update({
                "ai_accepted": ai_verification.verdict,
                "ai_feedback": ai_verification.feedback,
                "ai_confidence": ai_verification.confidence_score,
            })
        elif isinstance(ai_verification, dict) and "accepted" in ai_verification:
            # Fallback: dict-style result from error handling
            response_data.update({
                "ai_accepted": "rejected" if not ai_verification.get("accepted") else "accepted",
                "ai_feedback": ai_verification.get("feedback", "No feedback provided."),
                "ai_confidence": ai_verification.get("confidence", None),
            })
        else:
            # Handle failure case (AI service down, etc.)
            response_data.update({
                "ai_accepted": None,
                "ai_feedback": "AI verification failed or is temporarily unavailable.",
                "ai_confidence": None,
            })


        return Response(response_data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
            {'error': f"An error occurred: {str(e)}"},
            status=status.HTTP_400_BAD_REQUEST
        )



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def my_reports(request):
    # For each report, you might want to include location, comments, and votes.
    reports_qs = IncidentReport.objects.filter(reporter=request.user)
    reports = []
    for rpt in reports_qs:
        loc = getattr(rpt, 'location', None)
        reports.append({
            'id': rpt.id,
            'title': rpt.title,
            'description': rpt.description,
            'incident_type': rpt.incident_type,
            'severity': rpt.severity,
            'location': {
                'x': loc.x if loc else None,
                'y': loc.y if loc else None,
                'description': loc.description if loc else ''
            },
            'status': rpt.status,
            'is_anonymous': rpt.is_anonymous,
            'submitted_at': rpt.submitted_at,
            'updated_at': rpt.updated_at,
            'credibility_score': rpt.credibility_score,
            'serious_score': rpt.serious_score,
        })
    return JsonResponse({'reports': reports})


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def review_reports(request):
    if not is_report_handler(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    status_filter = request.GET.get('status', 'pending')
    reports_qs = IncidentReport.objects.filter(status=status_filter)
    reports = []
    for rpt in reports_qs:
        loc = rpt.location
        reports.append({
            'id': rpt.id,
            'title': rpt.title,
            'description': rpt.description,
            'incident_type': rpt.incident_type,
            'severity': rpt.severity,
            'location': {
                'x': loc.x if loc else None,
                'y': loc.y if loc else None,
                'description': loc.description if loc else ''
            },
            'submitted_at': rpt.submitted_at,
            'updated_at': rpt.updated_at,
            'reporter_email': rpt.reporter.email,
            'handler_email': rpt.handler.email if rpt.handler else None,
        })
    return JsonResponse({'reports': reports})


@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def update_report_status(request, report_id):
    if not is_report_handler(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    report = get_object_or_404(IncidentReport, id=report_id)
    try:
        data = json.loads(request.body.decode('utf-8'))
        new_status = data.get('status')
        if new_status in ['in_review', 'resolved', 'rejected']:
            if report.status != new_status:
                if new_status == 'in_review':
                    report.handler = request.user
                report.status = new_status
                report.save()
                reporter = report.reporter
                if new_status == 'resolved':
                    reporter.num_reports_pending = max(0, reporter.num_reports_pending - 1)
                    reporter.num_reports_resolved += 1
                    # Update the reporter's credibility score based on the report's credibility score
                    update_user_reputation(report.reporter)
                elif new_status == 'in_review':
                    reporter.num_reports_pending = max(0, reporter.num_reports_pending - 1)
                    reporter.num_reports_reviewed += 1
                reporter.save()
            return JsonResponse({'message': 'Status updated successfully'})
        else:
            return JsonResponse({'error': 'Invalid status value'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def report_detail(request, report_id):
    report = get_object_or_404(IncidentReport, id=report_id)
    

    # Retrieve related location, comments, and votes from separate models
    location_data = None
    if hasattr(report, 'location'):
        loc = report.location
        location_data = {
            'x': loc.x,
            'y': loc.y,
            'description': loc.description,
        }
    comments_qs = report.comments.all().order_by('timestamp')
    comments = list(comments_qs.values('id', 'user_id', 'comment', 'timestamp', 'edited_at'))
    votes_qs = report.votes.all()
    # Summarize votes, for example, count upvotes and downvotes:
    upvotes = votes_qs.filter(vote_type='upvote').count()
    downvotes = votes_qs.filter(vote_type='downvote').count()
    
    update_dynamic_credibility(report.reporter)
    return JsonResponse({
        'id': report.id,
        'title': report.title,
        'description': report.description,
        'incident_type': report.incident_type,
        'severity': report.severity,
        'location': location_data,
        'status': report.status,
        'is_anonymous': report.is_anonymous,
        'submitted_at': report.submitted_at,
        'updated_at': report.updated_at,
        'comments': comments,
        'credibility_score': report.credibility_score,
        'serious_score': report.serious_score,
        'votes': {"upvotes": upvotes, "downvotes": downvotes},
        'reporter': report.reporter.email if not report.is_anonymous else 'Anonymous',
        'handler': report.handler.email if report.handler else None,
        'attachment': report.attachment.url if report.attachment else None,

    })


@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def add_comment(request, report_id):
    report = get_object_or_404(IncidentReport, id=report_id)
    try:
        data = json.loads(request.body.decode('utf-8'))
        comment_text = data.get('comment')
        if not comment_text:
            return JsonResponse({"error": "Comment text is required."}, status=400)
        # Create a new ReportComment instance rather than appending to a JSON field
        new_comment = ReportComment.objects.create(
            report=report,
            user=request.user,
            comment=comment_text
        )
        return JsonResponse({
            "message": "Comment added successfully.",
            "comment": {
                "id": new_comment.id,
                "user_id": new_comment.user.id,
                "user_email": new_comment.user.email,
                "comment": new_comment.comment,
                "timestamp": new_comment.timestamp,
                "edited_at": new_comment.edited_at,
            }
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def update_report_scores(request, report_id):
    report = get_object_or_404(IncidentReport, id=report_id)
    if request.user != report.handler and request.user.role != 'admin':
        return JsonResponse({"error": "Unauthorized"}, status=403)
    try:
        data = json.loads(request.body.decode('utf-8'))
        cred_score = data.get('credibility_score')
        serious_score = data.get('serious_score')
        if cred_score is not None:
            if not isinstance(cred_score, int) or cred_score < 0 or cred_score > 100:
                return JsonResponse({"error": "credibility_score must be an integer between 0 and 100."}, status=400)
            report.credibility_score = cred_score
        if serious_score is not None:
            if not isinstance(serious_score, int) or serious_score < 0 or serious_score > 100:
                return JsonResponse({"error": "serious_score must be an integer between 0 and 100."}, status=400)
            report.serious_score = serious_score
        report.save()
        return JsonResponse({
            "message": "Scores updated successfully.",
            "credibility_score": report.credibility_score,
            "serious_score": report.serious_score
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def vote_report(request, report_id):
    report = get_object_or_404(IncidentReport, id=report_id)
    try:
        print("Incoming data:", request.data)
        print("Authenticated user:", request.user)
        vote_type = request.data.get("vote_type")
        if vote_type not in ["upvote", "downvote"]:
            return JsonResponse({"error": "Invalid vote type. Must be 'upvote' or 'downvote'."}, status=400)
        
        # Create or update a ReportVote instance for this user and report.
        vote, created = ReportVote.objects.get_or_create(
            report=report,
            user=request.user,
            defaults={'vote_type': vote_type}
        )
        if not created and vote.vote_type != vote_type:
            vote.vote_type = vote_type
            vote.save()
        
        # Calculate vote effect based on user role
        if vote_type == "upvote":
            vote_effect = 5 if request.user.role in ['staff', 'admin', 'security_official'] else 1
        else:
            vote_effect = -5 if request.user.role in ['staff', 'admin', 'security_official'] else -1
        
        update_user_reputation(report.reporter, vote_effect)
        update_dynamic_credibility(report.reporter)
        
        # Summarize votes
        votes_qs = report.votes.all()
        upvotes = votes_qs.filter(vote_type='upvote').count()
        downvotes = votes_qs.filter(vote_type='downvote').count()
        # Update the report's credibility score based on the votes
        return JsonResponse({
            "message": "Vote updated successfully.",
            "votes": {"upvotes": upvotes, "downvotes": downvotes}
        })
    except Exception as e:
        traceback.print_exc()  # 🔍 Prints detailed error to terminal
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def edit_or_remove_comment(request, report_id):
    # Instead of mutating a JSON field, fetch the ReportComment instance.
    try:
        data = json.loads(request.body.decode('utf-8'))
        comment_id = data.get("comment_id")  # Pass the ID of the comment to edit or remove
        action = data.get("action")
        if not comment_id or not action:
            return JsonResponse({"error": "Both 'comment_id' and 'action' are required."}, status=400)

        comment = get_object_or_404(ReportComment, id=comment_id, report__id=report_id)
        if comment.user.id != request.user.id and request.user.role != "admin":
            return JsonResponse({"error": "Unauthorized to modify this comment."}, status=403)

        if action == "edit":
            new_comment_text = data.get("comment")
            if not new_comment_text:
                return JsonResponse({"error": "New comment text is required for editing."}, status=400)
            comment.comment = new_comment_text
            comment.edited_at = datetime.datetime.utcnow()
            comment.save()
            message = "Comment edited successfully."
        elif action == "remove":
            comment.delete()
            message = "Comment removed successfully."
        else:
            return JsonResponse({"error": "Invalid action. Use 'edit' or 'remove'."}, status=400)

        return JsonResponse({"message": message})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)



def incidents_in_review(request):
    """
    Return all IncidentReports currently in review, sorted by most recently submitted,
    including location, reporter/handler emails, vote counts, and comment count.
    """
    in_review_reports = IncidentReport.objects.filter(status='in_review').order_by('-submitted_at')
    feed = []

    for rpt in in_review_reports:
        loc = getattr(rpt, 'location', None)

        # Count votes
        upvotes = rpt.votes.filter(vote_type='upvote').count()
        downvotes = rpt.votes.filter(vote_type='downvote').count()

        # Count comments
        comment_count = rpt.comments.count()

        # Attachment
        attachment_url = rpt.attachment.url if rpt.attachment else None


        feed.append({
            'id': rpt.id,
            'title': rpt.title,
            'description': rpt.description,
            'incident_type': rpt.incident_type,
            'severity': rpt.severity,
            'location': {
                'x': loc.x if loc else None,
                'y': loc.y if loc else None,
                'description': loc.description if loc else ''
            },
            'submitted_at': rpt.submitted_at,
            'updated_at': rpt.updated_at,
            'reporter_email': rpt.reporter.email if rpt.reporter else None,
            'handler_email': rpt.handler.email if rpt.handler else None,
            'upvotes': upvotes,
            'downvotes': downvotes,
            'comment_count': comment_count,
            'attachment': request.build_absolute_uri(attachment_url) if attachment_url else None,  # ✅
        })

    return JsonResponse({'incidents_in_review': feed})





def pending_report_locations(request):
    """
    Returns all locations of reports with status 'pending'
    """
    pending_locations = Location.objects.filter(report__status='pending')

    data = []
    for loc in pending_locations:
        data.append({
            "report_id": loc.report.id,
            "title": loc.report.title,
            "x": loc.x,
            "y": loc.y,
            "description": loc.description,
            "submitted_at": loc.report.submitted_at,
        })

    return JsonResponse({"pending_locations": data})



def incident_feed(request):
    """
    Return all IncidentReports, sorted by most recently submitted,
    including location, reporter/handler emails, vote counts, and comment count.
    """
    all_reports = IncidentReport.objects.all().order_by('-submitted_at')
    feed = []

    for rpt in all_reports:
        loc = getattr(rpt, 'location', None)

        # Count votes
        upvotes = rpt.votes.filter(vote_type='upvote').count()
        downvotes = rpt.votes.filter(vote_type='downvote').count()

        # Count comments
        comment_count = rpt.comments.count()

        # Attachment
        attachment_url = rpt.attachment.url if rpt.attachment else None

        feed.append({
            'id': rpt.id,
            'title': rpt.title,
            'description': rpt.description,
            'incident_type': rpt.incident_type,
            'severity': rpt.severity,
            'location': {
                'x': loc.x if loc else None,
                'y': loc.y if loc else None,
                'description': loc.description if loc else ''
            },
            'submitted_at': rpt.submitted_at,
            'updated_at': rpt.updated_at,
            'reporter_email': rpt.reporter.email if rpt.reporter else None,
            'handler_email': rpt.handler.email if rpt.handler else None,
            'upvotes': upvotes,
            'downvotes': downvotes,
            'comment_count': comment_count,
            'attachment': request.build_absolute_uri(attachment_url) if attachment_url else None,
        })

    return JsonResponse({'incidents': feed})


