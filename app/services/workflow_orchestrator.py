from app.agents.intent_agent import intent_agent
from app.agents.emergency_agent import emergency_agent
from app.agents.conversation_agent import conversation_agent

from app.services.session_manager import session_manager
from app.services.question_manager import question_manager
from app.services.doctor_service import doctor_service

class WorkflowOrchestrator:

    def process(self,session_id:str,message:str):
        # Step 0: Emergency Detection
        emergency_result = emergency_agent.check(message)
        if emergency_result.get("is_emergency",False):
            return{
                "reply":emergency_result["message"],
                "completed":True,
                "emergency":True,
                "severity":emergency_result["severity"],
                "reason":emergency_result["reason"],
                "recommended_action":emergency_result["recommended_action"]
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
        specialist = session.get("specialist")
        location = session.get("location")
        doctors = []
        if specialist and location:        
            doctors = doctor_service.search_doctors(
                location=location,
                specialist=specialist
            )

        #step 7: No Doctors Found
        if specialist and location and not doctors:
            return{
                "reply":(
                    f"Sorry, I could not find any "
                    f"{specialist} doctors in {location}"
                ),
                "completed": True,
                "emergency": False,
                "doctors": [],
                "session": session
            }    

        # Step 8: Build Doctor Response
        if doctors:
            doctor_names = ", ".join(doctor.get("name","Unknown Doctor") for doctor in doctors)
            answer = (
                f"I found {len(doctors)} {specialist} doctor(s) "
                f"in {location}: {doctor_names}."
            )
        else:
            answer = (
                f"Sorry, I could not find any {specialist} "
                f"doctors in {location}."
            )

        # Step 9: Build Doctor List
        doctor_list = []
        for doctor in doctors:
            doctor_list.append({
                "doctor": doctor.get("name"),
                "specialist": doctor.get("specialist"),
                "hospital": doctor.get("hospital"),
                "address": doctor.get("address"),
                "timing": doctor.get("timing"),
                "phone": doctor.get("phone")
            })

        #Step 10: Final Response
        return{
            "reply":answer,
            "completed": True,
            "emergency": False,
            "doctors": doctor_list,
            "session": session
        }

workflow_orchestrator = WorkflowOrchestrator()    