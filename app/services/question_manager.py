from app.schemas.intent import IntentResult

QUESTION_MAP = {
    "duration":"How long have you been experiencing these symptoms?",
    "age":"May I know your age?",
    "gender":"What is your gender?",
    "severity":"How severe are you symptoms?(Mild,Moderate or Severe)",
    "location":"Which city or area are you currently located?",
    "specialist": "Which type of specialist doctor are you looking for?"
}

class QuestionManager:
    
    def calculate_missing(self,intent: IntentResult):
        """
        Used immediately after Gemini returns an IntentResult.
        """
        missing = []

        if intent.intent.value == "symptom_analysis":

            if not intent.duration:
                missing.append("duration")

            if not intent.age:
                missing.append("age")

            if not intent.gender:
                missing.append("gender")

            if not intent.severity:
                missing.append("severity")

            if not intent.location:
                missing.append("location")

        elif intent.intent.value == "doctor_search":

            if not intent.specialist and not intent.symptoms:
                missing.append("specialist")

            if not intent.location:
                missing.append("location")

                

        intent.missing_information = missing

        return intent
    def calculate_missing_from_session(self, session: dict):
        missing = []

        if session.get("specialist"):

            if session.get("location") is None:
                missing.append("location")
                
            session["missing_information"] = missing
            return session

        if session.get("emergency"):

            if session.get("location") is None:
                missing.append("location")

            session["missing_information"] = missing
            return session

        if session.get("symptoms"):

            if session.get("location") is None:
                missing.append("location")

            if session.get("duration") is None:
                missing.append("duration")

            if session.get("age") is None:
                missing.append("age")

            if session.get("gender") is None:
                missing.append("gender")

            if session.get("severity") is None:
                missing.append("severity")

            session["missing_information"] = missing
            return session


    def next_question(self,session:dict):
        self.calculate_missing_from_session(session)
        if len(session["missing_information"]) == 0:
            session["expected_field"] = None
            return None
        field = session["missing_information"][0]
        session["expected_field"] = field
        return QUESTION_MAP[field]                          

question_manager = QuestionManager()