from app.agents.intent_agent import intent_agent
from app.agents.conversation_agent import conversation_agent
from app.agents.emergency_agent import emergency_agent

from app.services.session_manager import session_manager
from app.services.question_manager import question_manager
from app.services.doctor_service import doctor_service

class WorkflowOrchestrator:

    def process(self,session_id:str,message:str):
        # Step 0: Emergency Detection
        emergency_result = emergency_agent.detect(message)
        if emergency_result["is_emergency"]:
            return{
                "reply":emergency_agent.get_emergency_response(),
                "completed":True,
                "emergency":True,
                "emergency_signals":emergency_result["matched_patterns"],
                "session":session_manager.get(session_id)
            }
            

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
                "emergency":False,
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
                "emergency":False,
                "doctors": doctor_list,
                "session": session
            }

       # Step 7: Coversation Agent
        answer = conversation_agent.generate_reponse(session,doctors)
        return {
            "reply":answer,
            "completed":True,
            "emergency":False,
            "doctors":doctors,
            "session":session
        }

workflow_orchestrator = WorkflowOrchestrator()    