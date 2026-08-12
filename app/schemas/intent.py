from enum import Enum
from pydantic import BaseModel,Field

class IntentType(str,Enum):
    SYMPTOM_ANALYSIS = "symptom_analysis"
    DOCTOR_SEARCH = "doctor_search"
    APPOINTMENT = "appointment"
    LOCATION = "location"
    GENERAL_CHAT = "general_chat"
    GREETING = "greeting"
    UNKNOWN = "unknown"
    EMERGENCY = "emergency"

class IntentResult(BaseModel):
    intent: IntentType

    symptoms: list[str] = Field(default_factory=list)

    specialist: str | None = None

    emergency: bool = False

    confidence: float

    age: int | None = None
    gender: str | None = None
    duration: str | None = None
    severity: str | None = None
    location: str | None = None

    missing_information: list[str] = Field(default_factory=list)

    response: str | None = None