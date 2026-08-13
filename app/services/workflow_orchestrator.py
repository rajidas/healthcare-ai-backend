from app.agents.intent_agent import intent_agent
from app.agents.emergency_agent import emergency_agent
from app.agents.conversation_agent import conversation_agent

from app.services.session_manager import session_manager
from app.services.question_manager import question_manager
from app.services.doctor_service import doctor_service

from app.exceptions import (
    GeocodeError,
    OverpassError
)


class WorkflowOrchestrator:

    def process(self, session_id: str, message: str):

        # --------------------------------------------------
        # Step 1: Load Session
        # --------------------------------------------------
        session = session_manager.get(session_id)

        # --------------------------------------------------
        # Step 2: Detect Intent
        # --------------------------------------------------
        intent = intent_agent.classify(
            message,
            session
        )

        # --------------------------------------------------
        # Step 3: Update Session
        # --------------------------------------------------
        session = session_manager.update(
            session_id,
            intent
        )

        # --------------------------------------------------
        # Step 4: Emergency Detection
        # --------------------------------------------------
        emergency_result = emergency_agent.check(message)

        if emergency_result.get("is_emergency"):

            session["emergency"] = True

            

        # --------------------------------------------------
        # Step 5: Continue Existing Emergency Flow
        # --------------------------------------------------
        if session.get("emergency"):

            location = session.get("location")

            if not location:

                return {
                    "reply": (
                        "This may require immediate medical attention.\n\n"
                        "Please share your current location "
                        "so I can find nearby emergency hospitals."
                    ),
                    "completed": False,
                    "emergency": True                    
                }

            try:

                hospitals = doctor_service.search_doctors(
                    location=location,
                    specialist="emergency"
                )

            except GeocodeError:

                return {
                    "reply": (
                        "I am unable to access the location service right now. "
                        "Please try again later or proceed to the nearest hospital."
                    ),
                    "completed": True,
                    "emergency": True
                }

            except OverpassError:

                return {
                    "reply": (
                        "You may require urgent medical attention, but I am unable "
                        "to retrieve nearby hospitals at the moment due to high "
                        "traffic or a network issue. Please contact local emergency "
                        "services or visit the nearest hospital immediately."
                    ),
                    "completed": True,
                    "emergency": True
                }

            except Exception:

                return {
                    "reply": (
                        "An unexpected error occurred while searching for nearby "
                        "hospitals. Please contact emergency services or visit the "
                        "nearest hospital immediately."
                    ),
                    "completed": True,
                    "emergency": True
                }


            hospital_list = []

            for hospital in hospitals[:5]:

                hospital_list.append({
                    "name": hospital.get("name"),
                    "address": hospital.get("address"),
                    "phone": hospital.get("phone"),
                    "distance_km": hospital.get("distance_km")
                })

            session["emergency"] = False
            
            return {
                "reply": (
                    f"I found {len(hospital_list)} nearby hospitals "
                    f"near {location}. "
                    "Please seek medical attention immediately."
                ),
                "completed": True,
                "emergency": True,
                "hospitals": hospital_list,
                "session": session
            }
        

        # --------------------------------------------------
        # Step 6: Missing Information Check
        # --------------------------------------------------
        session = question_manager.calculate_missing_from_session(
            session
        )

        next_question = question_manager.next_question(session)

        if next_question:

            return {
                "reply": next_question,
                "completed": False,
                "emergency": False,
                "session": session
            }

        # --------------------------------------------------
        # Step 7: Doctor Search
        # --------------------------------------------------
        specialist = session.get("specialist")
        location = session.get("location")

        doctors = []

        if specialist and location:

            try:

                doctors = doctor_service.search_doctors(
                    location=location,
                    specialist=specialist
                )

            except GeocodeError:

                return {
                    "reply": (
                        "I'm unable to access the location service right now. "
                        "Please try again later."
                    ),
                    "completed": True,
                    "emergency": False
                }

            except OverpassError:

                return {
                    "reply": (
                        "Doctor and hospital search is currently unavailable "
                        "due to high traffic or a network issue. "
                        "Please try again in a few minutes."
                    ),
                    "completed": True,
                    "emergency": False
                }

            except Exception:

                return {
                    "reply": (
                        "An unexpected error occurred while searching for "
                        "healthcare facilities. Please try again later."
                    ),
                    "completed": True,
                    "emergency": False
                }

        # --------------------------------------------------
        # Step 8: No Results
        # --------------------------------------------------
        if specialist and location and not doctors:

            return {
                "reply": (
                    f"Sorry, I could not find "
                    f"{specialist} facilities near {location}."
                ),
                "completed": True,
                "emergency": False,
                "doctors": [],
                "session": session
            }

        # --------------------------------------------------
        # Step 9: Build Response
        # --------------------------------------------------
        if doctors:

            response_lines = []

            for idx, doctor in enumerate(doctors[:10], start=1):

                response_lines.append(
                    f"""
{idx}. {doctor.get('name')}

Address: {doctor.get('address')}
Phone: {doctor.get('phone')}
Distance: {doctor.get('distance_km')} km
"""
                )

            answer = (
                f"Found {len(doctors)} {specialist} facilities near {location}."
            )

        else:

            answer = (
                "I couldn't find matching facilities."
            )

        # --------------------------------------------------
        # Step 10: Response Payload
        # --------------------------------------------------
        doctor_list = []

        for doctor in doctors[:10]:

            doctor_list.append({
                "doctor_name": doctor.get("doctor_name", ""),
                "specialist": specialist,
                "hospital_chamber": doctor.get("name"),
                "address": doctor.get("address"),
                "phone": doctor.get("phone"),
                "website": doctor.get("website"),
                "distance_km": doctor.get("distance_km")
            })

        return {
            "reply": answer,
            "completed": True,
            "emergency": False,
            "doctors": doctor_list,
            "session": session
        }


workflow_orchestrator = WorkflowOrchestrator()