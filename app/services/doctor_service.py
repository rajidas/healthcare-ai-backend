from typing import Optional

class DoctorService:
    DOCTORS = [
        {
            "id":"DOC001",
            "name":"Dr. Amit Sharma",
            "specialist":"Cardiologist",
            "hospital":"ABC Hospital",
            "location":"Kolkata",
            "address":"Salt lake, Kolkata",
            "timing":"10:00 AM - 01:00 PM",
            "phone":"9876543210"
        },
        {
            "id":"DOC002",
            "name":"Dr. Raj Sen",
            "specialist":"Cardiologist",
            "hospital":"XYZ Medical Center",
            "location":"Kolkata",
            "address":"New Town, Kolkata",
            "timing":"05:00 PM - 08:00 PM",
            "phone":"9876543211"
        },
        {
            "id":"DOC003",
            "name":"Dr. Priya Das",
            "specialist":"Dermatologist",
            "hospital":"City Care Hospital",
            "location":"Kolkata",
            "address":"Park Street, Kolkata",
            "timing":"11:00 AM - 02:00 PM",
            "phone":"9876543212"
        },
        {
            "id":"DOC004",
            "name":"Dr. Ananya Roy",
            "specialist":"Pediatrician",
            "hospital":"Child Care Hospital",
            "location":"Kolkata",
            "address":"Rajarhat, Kolkata",
            "timing":"04:00 PM - 07:00 PM",
            "phone":"9876543213"
        }
    ]

    
    SPECIALIST_MAPPING = {
        "heart": "cardiologist",
        "cardiology": "cardiologist",
        "cardiologist": "cardiologist",
        "skin": "dermatologist",
        "dermatology": "dermatologist",
        "dermatologist": "dermatologist",
        "child": "pediatrician",
        "children": "pediatrician",
        "pediatrician": "pediatrician"
    }

    def search_doctors(
        self,
        location: str,
        specialist: Optional[str] = None
    ):
        if not location:
            return []

        location = location.strip().lower()

        results = [
            doctor
            for doctor in self.DOCTORS
            if location in doctor["location"].lower()
            or location in doctor["address"].lower()
        ]

        if specialist:
            specialist = specialist.strip().lower()

            normalized_specialist = self.SPECIALIST_MAPPING.get(
                specialist, # key to search
                specialist  # return this if kay not found
            )

            results = [
                doctor for doctor in results
                if normalized_specialist in doctor["specialist"].lower()
            ]

            return results

doctor_service = DoctorService()
      

