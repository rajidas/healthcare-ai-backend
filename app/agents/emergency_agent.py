import json
import logging

from app.services.gemini_service import gemini_service

logger = logging.getLogger(__name__)


EMERGENCY_PROMPT = """
You are an emergency medical triage assistant.

Your job is ONLY to determine whether the user's message
may describe a medical emergency.

You are not a doctor and must NOT diagnose.

Consider emergency warning signs such as:

- severe chest pain
- chest pressure
- difficulty breathing
- severe shortness of breath
- unconsciousness
- stroke symptoms
- paralysis
- difficulty speaking
- severe bleeding
- seizure
- severe allergic reaction
- blue lips or face
- suspected heart attack
- severe trauma
- poisoning
- overdose
- suicidal thoughts
- self-harm emergency

Return ONLY valid JSON.

{
  "is_emergency": true,
  "severity": "critical",
  "reason": "Brief explanation",
  "recommended_action": "Immediate emergency medical attention",
  "message": "Short safety message"
}

For non-emergency:

{
  "is_emergency": false,
  "severity": "normal",
  "reason": "No obvious emergency warning sign detected",
  "recommended_action": "Continue normal healthcare assessment",
  "message": ""
}
"""


class EmergencyAgent:

    def check(self, message: str) -> dict:

        prompt = f"""
{EMERGENCY_PROMPT}

Patient message:
{message}

Return JSON only.
"""

        try:

            response = gemini_service.generate_json(
                prompt
            )

            return {
                "is_emergency": response.get(
                    "is_emergency",
                    False
                ),
                "severity": response.get(
                    "severity",
                    "normal"
                ),
                "reason": response.get(
                    "reason",
                    ""
                ),
                "recommended_action": response.get(
                    "recommended_action",
                    ""
                ),
                "message": response.get(
                    "message",
                    ""
                ),
            }

        except Exception as ex:

            logger.exception(
                "Emergency detection failed"
            )

            return {
                "is_emergency": False,
                "severity": "normal",
                "reason": str(ex),
                "recommended_action":
                    "Continue normal assessment",
                "message": ""
            }


emergency_agent = EmergencyAgent()
