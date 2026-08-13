from app.services.osm_service import osm_service

from app.exceptions import (
    GeocodeError,
    OverpassError
)


class DoctorService:

    def search_doctors(
        self,
        location: str,
        specialist: str = None
    ):

        try:

            geo = osm_service.geocode(location)

            lat = geo["lat"]
            lon = geo["lon"]

            if specialist == "emergency":

                return osm_service.find_emergency_hospitals(
                    lat,
                    lon
                )

            if specialist:

                facilities = (
                    osm_service.find_specialist_facilities(
                        lat,
                        lon,
                        specialist
                    )
                )

                if facilities:
                    return facilities

            return osm_service.find_hospitals(
                lat,
                lon
            )

        except (GeocodeError, OverpassError):
            raise


doctor_service = DoctorService()