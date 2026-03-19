"""Geocoding service - convert address to coordinates."""
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError


def geocode_address(country='', state='', city=''):
    """Convert country/state/city to lat/lon. Returns (lat, lon) or (None, None)."""
    parts = [p.strip() for p in (city, state, country) if p and p.strip()]
    if not parts:
        return None, None
    query = ', '.join(parts)
    try:
        geolocator = Nominatim(user_agent='waps-wildfire-app')
        loc = geolocator.geocode(query, timeout=5)
        if loc:
            return loc.latitude, loc.longitude
    except (GeocoderTimedOut, GeocoderServiceError):
        pass
    return None, None
