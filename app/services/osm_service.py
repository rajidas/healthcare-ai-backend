import math
import requests
from typing import List, Optional


class OSMService:

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OVERPASS_URL = "https://overpass-api.de/api/interpreter"

    HEADERS = {
        "User-Agent": "HealthcareAssistant/1.0"
    }

    def geocode(self, location: str) -> Optional[dict]:

        try:
            response = requests.get(
                self.NOMINATIM_URL,
                params={
                    "q": location,
                    "format": "json",
                    "limit": 1
                },
                headers=self.HEADERS,
                timeout=10,
                verify=False
            )

            response.raise_for_status()

            results = response.json()

            if not results:
                return None

            return {
                "lat": float(results[0]["lat"]),
                "lon": float(results[0]["lon"]),
                "display_name": results[0].get("display_name")
            }

        except Exception as ex:
            print(f"Geocode Error: {ex}")
            return None

    def calculate_distance(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:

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

    def run_overpass_query(self, query: str) -> dict:

        try:

            response = requests.post(
                self.OVERPASS_URL,
                data=query,
                headers=self.HEADERS,
                timeout=30,
                verify=False
            )

            response.raise_for_status()

            return response.json()

        except Exception as ex:

            print(f"Overpass Error: {ex}")
            return {}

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

        hospitals.sort(
            key=lambda x: x.get("distance_km", 9999)
        )

        return hospitals[:10]

    def find_specialist_facilities(
        self,
        lat: float,
        lon: float,
        specialist: str,
        radius: int = 10000
    ):

        specialist = specialist.lower()

        specialty_map = {
            "cardiologist": "cardiology",
            "dermatologist": "dermatology",
            "neurologist": "neurology",
            "pediatrician": "pediatrics",
            "orthopedic": "orthopaedics",
            "orthopedician": "orthopaedics"
        }

        osm_specialty = specialty_map.get(
            specialist,
            specialist
        )

        query = f"""
[out:json];

(
  node
    ["healthcare"="doctor"]
    ["healthcare:speciality"="{osm_specialty}"]
    (around:{radius},{lat},{lon});

  way
    ["healthcare"="doctor"]
    ["healthcare:speciality"="{osm_specialty}"]
    (around:{radius},{lat},{lon});

  relation
    ["healthcare"="doctor"]
    ["healthcare:speciality"="{osm_specialty}"]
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

        if facilities:
            return facilities

        return self.find_hospitals(
            lat,
            lon,
            radius
        )

    def _parse_facilities(
        self,
        data: dict,
        source_lat: float,
        source_lon: float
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

            distance = self.calculate_distance(
                source_lat,
                source_lon,
                lat,
                lon
            )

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
                "lat": lat,
                "lon": lon,
                "distance_km": distance
            })

        facilities.sort(
            key=lambda x: x["distance_km"]
        )

        return facilities


osm_service = OSMService()