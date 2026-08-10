class EmergencyAgent:
    # High-risk symptoms that should trigger immediate
    # Emergency guidance
    EMERGENCY_PATTERNS = [
        "severe chest pain",
        "chest pain",
        "pressure in chest",
        "tightness in chest",

        "difficulty breathing",
        "difficulty in breathing",
        "shortness of breath",
        "cannot breath",
        "cant't breath",
        "unable to breath",

        "severe bleeding",
        "heavy bleeding",
        "uncontrolled bleeding",

        "unconscious",
        "unresponsive",
        "not responding",

        "fainted",
        "fainting",

        "seizure",
        "convulsion",

        "stroke",
        "face drooping",
        "slurred speech",
        "unable to speak",

        "paralysis",
        "sudden weakness",

        "severe allergic reaction",
        "anaphylaxis",

        "blue lips",
        "turning blue",

        "poisoning",
        "overdose",

        "suicidal",
        "suicide attempt",

        "severe burn",
        "major burn",

        "coughing blood",
        "vomiting blood",

        "severe abdominal pain"
    ]

    def detect(self,message:str) -> dict:
        """
        Detect obvious emergency/red-flag symptoms.

        Return:{
            "is_emergency":bool,
            "matched_patterns":list[str]
        }
        """
        if not message:
            return{
                "is_emergency":False,
                "matched_patterns":[]
            }
        text = message.lower().strip()
        matched_patterns = []

        patterns = sorted(
            self.EMERGENCY_PATTERNS,
            key=len,
            reverse=True
        )

        for pattern in patterns:

            if pattern in text:

                # Skip if already covered by a longer match
                if any(
                    pattern in existing and pattern != existing
                    for existing in matched_patterns
                ):
                    continue

                matched_patterns.append(pattern)

        return {
            "is_emergency": len(matched_patterns) > 0,
            "matched_patterns": matched_patterns
        }

    def get_emergency_response(self) -> str:
        return (
            "This may require urgent medical attention. "
            "Please seek emergency medical care immediately or "
            "connect your local emergency medical service. "
            "If possible, do not stay alone and ask someone nearby "
            "to help you get medical assistance. "
            "I cannot diagnose or determine the severity of an emergency "
            "through chat."
        )        

emergency_agent = EmergencyAgent()    