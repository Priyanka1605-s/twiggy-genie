from google import genai
from app.config import settings

assert settings.GEMINI_API_KEY, "Gemini API key is missing"

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

print("Gemini API key configured")

for model in client.models.list():
    if "flash" in model.name.lower():
        print(model.name)
