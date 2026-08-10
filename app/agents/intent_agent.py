import logging

from app.prompts.intent_prompt import INTENT_PROMPT
from app.schemas.intent import IntentResult
from app.services.gemini_service import gemini_service
from app.services.question_manager import question_manager

logger = logging.getLogger(__name__)


class IntentAgent:
    def classify(self, user_message: str,session:dict) -> IntentResult:
        prompt = f"""
{INTENT_PROMPT}

Current Conversation Context

Symptoms:{session.get("symptoms")}
Age:{session.get("age")}
Gender:{session.get("gender")}
Duration:{session.get("duration")}
Severity:{session.get("severity")}
Location:{session.get("location")}

Current User message:
{user_message}

Use the conversation context to extract any newly provided information. If the user is answering a previous question, update only that field.
Return JSON only.
"""

        result = gemini_service.generate_json(prompt)
        intent = IntentResult.model_validate(result)
        intent = question_manager.calculate_missing(intent)
        return intent


intent_agent = IntentAgent()