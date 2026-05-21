from app.core.config import settings
from google import genai


client = genai.Client(api_key=settings.google_api_key)
