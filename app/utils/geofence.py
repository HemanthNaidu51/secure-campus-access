from geopy.distance import geodesic
from app import config

def inside_campus(lat: float, lon: float) -> bool:
    campus_center = config.CAMPUS_CENTER
    radius = config.CAMPUS_RADIUS_METERS
    dist = geodesic((lat, lon), campus_center).meters
    return dist <= radius
