
from openai import OpenAI

# Hugging Face API token and headers.
HF_API_TOKEN = "token"  # Replace with your HF token
HF_HEADERS = {"Authorization": f"Bearer {HF_API_TOKEN}"}

# OpenRouter API token and initialization.
OPENROUTER_API_KEY = "token"  # Replace with your OpenRouter API key
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Optionally, you can even initialize the client here if you want it available as a setting:
from openai import OpenAI  # or however you import/initialize your client
OPENROUTER_CLIENT = OpenAI(
    base_url=OPENROUTER_BASE_URL,
    api_key=OPENROUTER_API_KEY,
)