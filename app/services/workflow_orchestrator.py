from app.agents.intent_agent import intent_agent
from app.services.session_manager import session_manager
from app.services.question_manager import question_manager
from app.services.gemini_service import gemini_service
from app.services.doctor_service import doctor_service

class WorkflowOrchestrator:

    def process(self,session_id:str,message:str):
        # Step 1: Load session.
        session = session_manager.get(session_id)

        # Step 2: Detect intent.
        intent = intent_agent.classify(message, session)

        # Step 3: Update session.
        session = session_manager.update(session_id,intent)

        # Step 4: Find missing information.
        session = question_manager.calculate_missing_from_session(session)

        # Step 5: Ask next question if anything is missing.
        next_question = question_manager.next_question(session)
        if next_question:
            return{
                "reply":next_question,
                "completed": False,
                "session":session
            }
      # Step 6 : Doctor Search
        if session.get("specialist") and session.get("location"):

            doctors = doctor_service.search_doctors(
                location=session.get("location"),
                specialist=session.get("specialist")
            )

            if not doctors:
                return {
                    "reply": f"Sorry, I could not find any {session.get('specialist')} in {session.get('location')}.",
                    "completed": True,
                    "doctors": [],
                    "session": session
                }

            doctor_list = [
                {
                    "doctor": doctor["name"],
                    "specialist": doctor["specialist"],
                    "hospital": doctor["hospital"],
                    "address": doctor["address"],
                    "timing": doctor["timing"],
                    "phone": doctor["phone"]
                }
                for doctor in doctors
            ]

            return {
                "reply": (
                    f"I found {len(doctors)} "
                    f"{session.get('specialist')} doctor(s) "
                    f"in {session.get('location')}."
                ),
                "completed": True,
                "doctors": doctor_list,
                "session": session
            }

       # Step 7: Everything collected -> Ask Gemini for final assistant. 
        prompt = f"""
You are a healthcare assistant.

Collected Information:

Symptoms:
{session.get("symptoms")}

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

Provide a short mediacal summery and recommend the next step.
Do NOT ask any more questions.
"""
        answer = gemini_service.generate_text(prompt)

        return{
            "reply":answer,
            "completed": True,
            "session":session
        } 

workflow_orchestrator = WorkflowOrchestrator()    