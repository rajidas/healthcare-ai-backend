from copy import deepcopy

DEFAULT_SESSION = {
    "history":[],
    "symptoms":[],
    "specialist":None,
    "age":None,
    "gender":None,
    "duration":None,
    "severity":None,
    "location":None,

    #New fields
    "expected_field":None,
    "missing_information":[],
    "conversation_started":False
}

class SessionStore:
    def __init__(self):
        # Stores all active session in memory
        self.sessions = {}

    def get(self, session_id:str):
        """
        Get an existing session.
        If the session does not exist, create a new session using a deep copy of DEFAULT_SESSION.
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = deepcopy(DEFAULT_SESSION)
        return self.sessions[session_id]

    def update(self, session_id: str, data: dict):
        """
        Update an existing session with new information.
        None value are ignored so that existing information is not accidentally overwritten.
        """
        session = self.get(session_id)
        for key, value in data.items():
            # Do not overwrite existing data with none            
            if value is None:
                continue
                # Symptoms are stored as a list
            if key == "symptoms":
                if not isinstance(value,list):
                    value = [value]
                for symptom in value:
                    if symptom and symptom not in session["symptoms"]:
                        session["symptoms"].append(symptom)
                        # History contains conversation object
            elif key == "history":
                if isinstance(value,list):
                    session["history"].extend(value)
                else:
                    session["history"].append(value)
            else:
                session[key] = value

        return session

    def clear(self,session_id:str):
        """
        Remove a session completely.
        """
        if session_id in self.sessions:
            del self.sessions[session_id]

    def exists(self,session_id:str) ->bool:
        """
        Check wheather a session already esists.
        """        
        return session_id in self.sessions

# Global session store            
session_store = SessionStore()                
