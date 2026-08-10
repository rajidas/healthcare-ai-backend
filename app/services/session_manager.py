from app.state.session_store import session_store

class SessionManager:

    def __init__(self):
        self.store = session_store

    def get(self, session_id: str) -> dict:
        """
        Get an existing session or create a new one.
        """
        return self.store.get(session_id)

    def update(self, session_id: str, intent) -> dict:
        """
        Update session using information extracted by Intent Agent.
        """
        session = self.store.get(session_id)

        #-------------------------
        # Symptoms
        #-------------------------
        if intent.symptoms:
            existing_symptoms = session.get("symptoms",[])

            for symptom in intent.symptoms:
                if symptom not in existing_symptoms:
                    existing_symptoms.append(symptom)
            session["symptoms"] = existing_symptoms


        #-------------------------
        # Specialist
        #-------------------------
        if intent.specialist:
            session["specialist"] = intent.specialist

        #-------------------------
        # Age
        #------------------------- 
        if intent.age is not None:
            session["age"] = intent.age

        #-------------------------
        # Gender
        #------------------------- 
        if intent.gender:
            session["gender"] = intent.gender

        #-------------------------
        # Duration
        #-------------------------   
        if intent.duration:
            session["duration"] = intent.duration

        #-------------------------
        # Severity
        #------------------------- 
        if intent.severity:
            session["severity"] = intent.severity

        #-------------------------
        # Location
        #-------------------------
        if intent.location:
            session["location"] = intent.location

        #-------------------------
        # Save expected field
        #-------------------------   
        if hasattr(intent,"expected_field"):
            session["expected_field"] = intent.expected_field

        #-------------------------
        # Recalculate missing information
        #-------------------------
        return session

session_manager = SessionManager()                                   