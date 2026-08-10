from app.services.gemini_service import gemini_service

class ConversationAgent:

    def generate_reponse(
        self,
        session:dict,
        doctors: list | None = None
        ) -> str:

        doctors = doctors or []

        prompt = f"""
You are a healthcare AI assistant.

Your role is to provide a clear, helpful and safe response based on the information collected from the patient.

Patient information:

Symptoms:
{session.get('symptoms',[])}

Specialist:
{session.get("specialist")}

Duration:
{session.get("duration")}

Severity:
{session.get("severity")}

Age:
{session.get("age")}

Gender:
{session.get("gender")}

Location:
{session.get("location")}

Available doctors:
{session.get("doctors")}

Missing Information:
{session['missing_information']}

Instructions:
1. Do not diagnose the patient.
2. Do not claim that a disease is confirmed.
3. Provide a short and easy-to-understand response.
4. If doctors are available, present the doctor names, specialist and chember information clearly.
5. I no doctors are available, explain that no matching doctors was found.
6. Recomended appropriate medical consultation when needed.
7. Do not ask additional questions if all required information has already been collected.
8. For serious symptoms, recommend urgent mediacl attention.

Return only the response that should be shown to the patient.
"""

        return gemini_service.generate_text(prompt)

conversation_agent = ConversationAgent()    
