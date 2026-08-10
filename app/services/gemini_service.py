import json
import logging 
from typing import Any

from google import genai

from app.config import settings

logger = logging.getLogger(__name__)

class GeminiService:
        def __init__(self):
            self.client = genai.Client(
                api_key=settings.GEMINI_API_KEY
            )
            self.model = settings.GEMINI_MODEL

        def generate_text(self, prompt: str) -> str:
            try:
                response= self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                return response.text.strip()

            except Exception as ex:
                logger.exception(ex)
                raise

        def generate_json(self,prompt:str) -> dict[str,Any]:
                response = self.generate_text(prompt)
                response = response.replace("```json","")
                response = response.replace("```","")
                response = response.strip()
                return json.loads(response)

gemini_service = GeminiService()            