class OSMServiceError(Exception):
    pass


class GeocodeError(OSMServiceError):
    pass


class OverpassError(OSMServiceError):
    pass