import math
import requests

from app.exceptions import (
    GeocodeError,
    OverpassError
)


class OSMService:

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OVERPASS_URL = "https://overpass-api.de/api/interpreter"

    HEADERS = {
        "User-Agent": "HealthcareAssistant/1.0"
    }

    def geocode(self, location: str):

        try:

            response = requests.get(
                self.NOMINATIM_URL,
                params={
                    "q": location,
                    "format": "json",
                    "limit": 1
                },
                headers=self.HEADERS,
                timeout=60,
                verify=False
            )

            response.raise_for_status()

            results = response.json()

            if not results:
                raise GeocodeError(
                    f"Location not found: {location}"
                )

            return {
                "lat": float(results[0]["lat"]),
                "lon": float(results[0]["lon"]),
                "display_name": results[0].get("display_name")
            }

        except Exception as ex:

            raise GeocodeError(str(ex))

    def calculate_distance(
        self,
        lat1,
        lon1,
        lat2,
        lon2
    ):

        r = 6371

        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)

        a = (
            math.sin(d_lat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(d_lon / 2) ** 2
        )

        c = 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

        return round(r * c, 2)

    def run_overpass_query(self, query: str):

        try:

            response = requests.post(
                self.OVERPASS_URL,
                data=query,
                headers=self.HEADERS,
                timeout=60,
                verify=False
            )

            response.raise_for_status()

            return response.json()

        except Exception as ex:

            raise OverpassError(str(ex))

    def find_hospitals(
        self,
        lat: float,
        lon: float,
        radius: int = 5000
    ):

        query = f"""
[out:json];

(
  node["amenity"="hospital"]
    (around:{radius},{lat},{lon});

  way["amenity"="hospital"]
    (around:{radius},{lat},{lon});

  relation["amenity"="hospital"]
    (around:{radius},{lat},{lon});
);

out center tags;
"""

        data = self.run_overpass_query(query)

        return self._parse_facilities(
            data,
            lat,
            lon
        )

    def find_emergency_hospitals(
        self,
        lat: float,
        lon: float,
        radius: int = 10000
    ):

        hospitals = self.find_hospitals(
            lat,
            lon,
            radius
        )

        return hospitals[:10]

    def find_specialist_facilities(
        self,
        lat: float,
        lon: float,
        specialist: str,
        radius: int = 10000
    ):

        speciality_map = {
            "cardiologist": "cardiology",
            "dermatologist": "dermatology",
            "neurologist": "neurology",
            "pediatrician": "pediatrics",
            "orthopedic": "orthopaedics",
            "orthopedician": "orthopaedics"
        }

        osm_speciality = speciality_map.get(
            specialist.lower(),
            specialist.lower()
        )

        query = f"""
[out:json];

(
  node
    ["healthcare"="doctor"]
    ["healthcare:speciality"="{osm_speciality}"]
    (around:{radius},{lat},{lon});

  way
    ["healthcare"="doctor"]
    ["healthcare:speciality"="{osm_speciality}"]
    (around:{radius},{lat},{lon});

  relation
    ["healthcare"="doctor"]
    ["healthcare:speciality"="{osm_speciality}"]
    (around:{radius},{lat},{lon});
);

out center tags;
"""

        data = self.run_overpass_query(query)

        facilities = self._parse_facilities(
            data,
            lat,
            lon
        )

        return facilities

    def _parse_facilities(
        self,
        data,
        source_lat,
        source_lon
    ):

        facilities = []

        for element in data.get("elements", []):

            tags = element.get("tags", {})

            lat = (
                element.get("lat")
                or element.get("center", {}).get("lat")
            )

            lon = (
                element.get("lon")
                or element.get("center", {}).get("lon")
            )

            if lat is None or lon is None:
                continue

            facilities.append({
                "name": tags.get(
                    "name",
                    "Unknown Facility"
                ),
                "address": tags.get(
                    "addr:full",
                    tags.get("addr:street", "")
                ),
                "phone": tags.get(
                    "phone",
                    tags.get("contact:phone", "")
                ),
                "website": tags.get(
                    "website",
                    tags.get("contact:website", "")
                ),
                "distance_km": self.calculate_distance(
                    source_lat,
                    source_lon,
                    lat,
                    lon
                )
            })

        facilities.sort(
            key=lambda x: x["distance_km"]
        )

        return facilities


osm_service = OSMService()