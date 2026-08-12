import json
from app.services.gemini_service import gemini_service

EMERGENCY_PROMPT = """
You are an emergency medical triage assistant.

Your job is ONLY to identify whether the user's message may describe a medical emergency.

You are not a doctor and must NOT diagnose the patient.

Consider emergency warning signs such as:
- severe chest pain or pressure
- difficulty breathing or severe shortness of breath
- unconsciousness or loss of consciousness 
- sudden weekness or paralysis
- difficulty speaking
- severe bleeding
- seizure
- severe allergic reaction
- blue lips or face
- suspected stroke
- suspected heart attack
- severe trauma
- poisoning or overdose
- suicidal/self-harm emergency
- any situation where immediate medical attention may be required

Return ONLY valid JSON

Format:

{
    "is_emergency": true,
    "severity": "critical"
    "reason": "Brief explanation",
    "recommended_action": "Immediate emergency medical attention",
    "message": "Short safety message for the patient"
}

If the situation does not appear to bean emergency:

{
    "is_emergency": false,
    "severity": "normal",
    "reason": "No obvious emergency warning sign detected"
    "recommended_action": "Continue normal healthcare assessment",
    "message":""
}

Severity must be one of:

"critical"
"high"
"normal"

Never provide a dignoseis.
Never tell the user that they defintely have a diasease.
"""

class EmergencyAgent:
    def check(self, message:str) -> dict:
        prompt = f"""
{EMERGENCY_PROMPT}

Patient message:
{message}
"""

        response = gemini_service.generate_text(prompt)
        return self._parse_response(response)

    def _parse_response(self, response:str) -> dict:
        try:
            result = json.loads(response)

            return{
                "is_emergency": bool(result.get("is_emergency",False)),
                "severity": result.get(
                    "severity",
                    "normal"
                ),
                "reason": result.get(
                    "reason",
                    ""
                ),
                "recommended_action":result.get(
                    "recommended_action",
                    ""
                ),
                "message":result.get(
                    "message",
                    ""
                )
            }
        except (json.JSONDecodeError,TypeError):
            # Safe fallback
            return{
                "is_emergency": False,
                "severity": "normal",
                "reason": "",
                "recommended_action": "",
                "message": ""
            }

emergency_agent = EmergencyAgent()        