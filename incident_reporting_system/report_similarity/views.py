import json
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from report_incident.models import IncidentReport
from .models import ReportEmbedding
from .utils import generate_embedding, cosine_similarity
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def update_embedding_for_report(report):
    """
    Ensure that a ReportEmbedding exists for the given report.
    If it does not exist or if the embedding is empty, generate it from the report description.
    Returns the embedding vector.
    """
    embedding_obj, created = ReportEmbedding.objects.get_or_create(report=report)
    # Regenerate the embedding if it is missing or if you want to refresh it
    if not embedding_obj.embedding:
        embedding_obj.embedding = generate_embedding(report.description)
        embedding_obj.save()
    return embedding_obj.embedding  

@csrf_exempt
def recalc_embedding(request, report_id):
    """
    Endpoint to (re)calculate and update the embedding for a given report.
    POST request only.
    """
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST method is allowed.")
    
    report = get_object_or_404(IncidentReport, pk=report_id)
    embedding_obj, created = ReportEmbedding.objects.get_or_create(report=report)
    # Force re-calculate the embedding.
    embedding_obj.embedding = generate_embedding(report.description)
    embedding_obj.save()
    
    return JsonResponse({
        "report_id": report.id,
        "title": report.title,
        "embedding": embedding_obj.embedding,
    })

@csrf_exempt
def similar_reports(request, report_id):
    """
    Endpoint that returns a list of reports similar to the specified report.
    It uses cosine similarity between the embedding vectors.
    """
    report = get_object_or_404(IncidentReport, pk=report_id)
    current_embedding = update_embedding_for_report(report)
    
    similar_list = []
    
    # Loop over all other reports
    for other in IncidentReport.objects.exclude(pk=report_id):
        try:
            other_embedding = update_embedding_for_report(other)
        except Exception:
            continue  # Skip if embedding cannot be generated
        similarity_score = cosine_similarity(current_embedding, other_embedding)
        similar_list.append({
            "report_id": other.id,
            "title": other.title,
            "description": other.description,
            "similarity": similarity_score,
        })
    
    # Sort by similarity (highest first)
    similar_list_sorted = sorted(similar_list, key=lambda x: x["similarity"], reverse=True)
    
    return JsonResponse(similar_list_sorted, safe=False)
