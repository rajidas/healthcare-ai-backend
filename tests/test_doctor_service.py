from app.services.doctor_service import doctor_service


def test_search_doctors_returns_results_for_location_without_specialist():
    doctors = doctor_service.search_doctors(location="Kolkata")

    assert doctors, "Expected doctor results for Kolkata"
    assert len(doctors) > 0
