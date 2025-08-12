from django.shortcuts import render
from django.http import JsonResponse
# Create your views here.
import requests 
from django.views.decorators.csrf import csrf_exempt
from .utils import image_captioning, parse_json_caption
import json
import os
from . import settings

#rom django.conf import settings

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import os
import json
from tempfile import NamedTemporaryFile

@csrf_exempt
def ai_auto_complete(request):
    """
    Auto-completes a report by verifying the uploaded image, then generating description, title, and type.
    Rejects deepfakes or unrelated (non-incident) content.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=405)

    uploaded_image = request.FILES.get("image")
    if not uploaded_image:
        return JsonResponse({"error": "No image file provided"}, status=400)

    # Save the uploaded image temporarily to disk
    try:
        with NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            for chunk in uploaded_image.chunks():
                temp_file.write(chunk)
            temp_image_path = temp_file.name
    except Exception as e:
        return JsonResponse({"error": f"Failed to save uploaded image: {str(e)}"}, status=500)

    try:
        # Step 1: Deepfake check (Uncomment to use)
        # deepfake_result = call_deepfake_api(temp_image_path)
        # if deepfake_result["final_classification"] == "fake":
        #     return JsonResponse({
        #         "status": "rejected",
        #         "reason": "Image appears to be fake",
        #         "deepfake_score": deepfake_result
        #     }, status=403)

        # Step 2: Generate caption
        caption = image_captioning(temp_image_path)
        parsed = parse_json_caption(caption)

        # Step 3: Reject if not incident-related (Uncomment to use)
        # accepted_types = {
        #     "Security", "Safety", "Medical", "Environmental", "Technology",
        #     "Behavioral", "Transportation", "Facility and Infrastructure", "Operational"
        # }
        # if parsed["type"] not in accepted_types:
        #     return JsonResponse({
        #         "status": "rejected",
        #         "reason": f"Image classified as unrelated type: {parsed['type']}",
        #         "auto_caption": parsed
        #     }, status=422)

        return JsonResponse({
            "status": "accepted",
            "auto_filled_description": parsed["description"],
            "auto_filled_title": parsed["title"],
            "suggested_type": parsed["type"],
            # "deepfake_score": deepfake_result
        })

    finally:
        # Clean up the temp file
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)

# @csrf_exempt
# def ai_verfication(request):

#     """
#     AI-verifies a report. Takes report data and lets the LLM validate logic, consistency, and relevance.
#     Returns whether it's accepted and why.
#     """
#     if request.method != "POST":
#         return JsonResponse({"error": "Invalid request method"}, status=405)

#     data = json.loads(request.body.decode("utf-8"))

#     report_text = f"""
#     Please act as a safety auditor.
#     Review the following report and assess whether it's valid, complete, and makes sense.

#     Title: {data.get('title')}
#     Description: {data.get('description')}
#     Type: {data.get('type')}
#     Location: {data.get('location')}
#     Reporter: {data.get('reporter', 'Anonymous')}

#     Based on this, provide:
#     - Whether it's accepted (true/false)
#     - A short feedback explaining why
#     - A confidence score from 0 to 1
#     Output format:
#     {{
#         "accepted": true/false,
#         "feedback": "...",
#         "confidence": 0.xx
#     }}
#     """

#     try:
#         response = settings.OPENROUTER_CLIENT.chat.completions.create(
#             model="qwen/qwen2.5-72b-instruct",
#             messages=[
#                 {"role": "user", "content": report_text}
#             ]
#         )
#         result_json = json.loads(response.choices[0].message.content.strip())
#     except Exception as e:
#         return JsonResponse({
#             "accepted": False,
#             "feedback": f"Verification failed: {str(e)}",
#             "confidence": 0.0
#         }, status=500)

#     return JsonResponse(result_json)