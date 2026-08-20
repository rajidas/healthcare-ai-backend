from app.services.osm_service import osm_service


class DoctorService:

    def search_doctors(
        self,
        location: str,
        specialist: str = None
    ):

        geo = osm_service.geocode(location)

        if not geo:
            return []

        lat = geo["lat"]
        lon = geo["lon"]

        # Emergency Search
        if specialist == "emergency":

            return osm_service.find_emergency_hospitals(
                lat,
                lon
            )

        # Specialist Search
        if specialist:

            facilities = osm_service.find_specialist_facilities(
                lat,
                lon,
                specialist
            )

            if facilities:
                return facilities

        # Fallback
        return osm_service.find_hospitals(
            lat,
            lon
        )


doctor_service = DoctorService()