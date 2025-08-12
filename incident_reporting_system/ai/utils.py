
import os
import json
import base64
from django.conf import settings 
# ==================== Image Captioning Function ====================
def image_captioning(image_path):
    """
    Uses Qwen/Qwen2.5-VL-72B-Instruct to generate a caption from a local image.
    Reads the local image, base64 encodes it, constructs a data URL, and calls the API.
    """
    # Read and encode the local image.
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    b64_str = base64.b64encode(image_bytes).decode("utf-8")
    # Construct a data URL (adjust MIME type if necessary).
    data_url = f"data:image/jpeg;base64,{b64_str}"

    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text", 
                    "text": "Describe the following image in detail, and then output a JSON object with exactly the following keys: 'description', 'title', and 'type'. The 'description' should provide a detailed account of the image; the 'title' should be a short, concise title; and the 'type' should be one of these options: Security, Safety, Medical, Environmental, Technology, Behavioral, Transportation, Facility and Infrastructure, Operational. Do not include any extra text or formatting outside of the JSON object. The output should exactly match the following format: { \"description\": \"...\", \"title\": \"...\", \"type\": \"...\" }"
                },
                {"type": "image_url", "image_url": {"url": data_url}}
            ]
        }
    ]
       # Note: the next line referencing settings.HF_HEADERS is a stray call and can be removed.
    try:
        completion = settings.OPENROUTER_CLIENT.chat.completions.create(
            extra_headers={},
            model="qwen/qwen2.5-vl-72b-instruct:free",
            messages=messages
        )
        caption = completion.choices[0].message.content.strip()
    except Exception as e:
        print("Error in captioning API call:", e)
        # Return a valid JSON string as fallback.
        caption = json.dumps({
            "description": "Unable to generate caption.",
            "title": "",
            "type": ""
        })
    return caption


# ----- Deep Fake Detection Function -----
def call_deepfake_api(image_path):
    """
    Calls the Hugging Face deep fake detection API.
    Reads the image from disk, sends it to the API,
    and returns a dictionary with the final classification and scores.
    """
    API_URL = "https://api-inference.huggingface.co/models/prithivMLmods/Deepfake-Detection-Exp-02-21"
    
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file {image_path} not found.")
    
    with open(image_path, "rb") as f:
        data = f.read()
    
    response = requests.post(API_URL, headers=settings.HF_HEADERS, data=data)
    
    try:
        result = response.json()
    except json.decoder.JSONDecodeError:
        result = [{"label": "real", "score": 1.0}]
    
    # Process the result:
    fake_labels = {"deepfake", "artificial"}
    score_real = 0.0
    score_fake = 0.0
    for pred in result:
        label = pred.get("label", "").lower()
        score = pred.get("score", 0)
        if label == "real":
            score_real += score
        elif label in fake_labels:
            score_fake += score
    
    total = score_real + score_fake
    if total > 0:
        p_real = score_real / total
        p_fake = score_fake / total
    else:
        p_real = 1.0
        p_fake = 0.0
        
    final_classification = "fake" if p_fake > p_real + 0.06 else "real"
    
    return {
        "final_classification": final_classification,
        "p_real": p_real,
        "p_fake": p_fake
    }


# ------------------------- Helper: Parse JSON Caption -------------------------
import re

def parse_json_caption(full_caption):
    """
    Parses a JSON-formatted caption string that contains exactly the keys:
    "description", "title", and "type".

    Returns a dictionary with these keys, or empty strings if parsing fails.
    """
    try:
        # Extract JSON using regex
        match = re.search(r'\{.*?\}', full_caption, re.DOTALL)
        if match:
            json_str = match.group(0)
            parsed = json.loads(json_str)
            description = parsed.get("description", "").strip()
            title = parsed.get("title", "").strip()
            type_ = parsed.get("type", "").strip()
            return {"description": description, "title": title, "type": type_}
        else:
            print("No JSON object found in caption.")
            return {"description": full_caption.strip(), "title": "", "type": ""}
    except json.decoder.JSONDecodeError as e:
        print("JSON parsing error:", e)
        return {"description": full_caption.strip(), "title": "", "type": ""}


import json
import re
from django.conf import settings
from report_incident.models import AIVerification

def ai_verification_util(report, attachment_description, attachment_title, attachment_type):
    """
    Calls the AI model to verify the report and provide feedback on its validity.
    """
    # Prepare the prompt for the AI model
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
        # Make API call to AI model (replace this with your own model interaction)
        resp = settings.OPENROUTER_CLIENT.chat.completions.create(
            model="qwen/qwen2.5-vl-72b-instruct:free",  # Example model name
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Extract AI response
        raw_content = resp.choices[0].message.content
        message_content = raw_content.decode('utf-8', errors='replace').strip() if isinstance(raw_content, bytes) else raw_content.strip()

        if not message_content:
            raise ValueError("Empty AI response.")

        # Extract valid JSON from AI response
        json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
        if json_match:
            ai_result = json.loads(json_match.group())
        else:
            raise ValueError(f"No valid JSON found in AI response: {message_content}")
        
        # Record AI Verification
        ai_verification = AIVerification.objects.create(
            submission=report,
            verdict='accepted' if ai_result.get("accepted", False) else 'rejected',
            feedback=ai_result.get("feedback", ""),
            confidence_score=ai_result.get("confidence", 0.0),
            model_version="qwen/qwen2.5-vl-72b-instruct:free"
        )
        return ai_verification

    except Exception as e:
        return {
            "accepted": False,
            "feedback": f"AI verification error: {str(e)}",
            "confidence": 0.0,
        }
