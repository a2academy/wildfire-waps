"""
Weather data service - uses NOAA Weather.gov API (no API key required).
Data sources: weather.gov, weather.com, accuweather (per PDF).
"""
import requests
from django.conf import settings


def fetch_weather_for_location(lat, lon):
    """
    Fetch weather for a lat/lon using NOAA Weather.gov API.
    Returns wind speed, direction, and other conditions.
    """
    if lat is None or lon is None:
        return None

    # Weather.gov uses grid points - first get the grid
    points_url = f"https://api.weather.gov/points/{lat},{lon}"
    try:
        resp = requests.get(points_url, headers={'User-Agent': 'WAPS/1.0'}, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        props = data.get('properties', {})
        forecast_url = props.get('forecast')
        if not forecast_url:
            return _fallback_weather(lat, lon)

        forecast = requests.get(forecast_url, headers={'User-Agent': 'WAPS/1.0'}, timeout=10)
        forecast.raise_for_status()
        fc_data = forecast.json()
        periods = fc_data.get('properties', {}).get('periods', [])
        if periods:
            current = periods[0]
            wind = current.get('windSpeed', '')
            return {
                'temperature': current.get('temperature'),
                'wind_speed': wind,
                'wind_direction': current.get('windDirection', ''),
                'short_forecast': current.get('shortForecast', ''),
                'detailed_forecast': current.get('detailedForecast', ''),
            }
    except (requests.RequestException, ValueError, KeyError):
        pass
    return _fallback_weather(lat, lon)


def _fallback_weather(lat, lon):
    """Return placeholder when API fails."""
    return {
        'temperature': None,
        'wind_speed': 'Unknown',
        'wind_direction': 'Unknown',
        'short_forecast': 'Data temporarily unavailable',
        'detailed_forecast': 'Weather data could not be loaded. Check weather.gov for your area.',
    }


def parse_wind_direction(text):
    """
    Parse wind direction from text like 'NNE at 15 mph' or 'From the North'.
    Returns degrees (0-360) if parseable, else None.
    """
    if not text:
        return None
    text = str(text).upper()
    directions = {
        'N': 0, 'NNE': 22.5, 'NE': 45, 'ENE': 67.5, 'E': 90,
        'ESE': 112.5, 'SE': 135, 'SSE': 157.5, 'S': 180,
        'SSW': 202.5, 'SW': 225, 'WSW': 247.5, 'W': 270,
        'WNW': 292.5, 'NW': 315, 'NNW': 337.5,
    }
    for name, deg in directions.items():
        if name in text or text.startswith(name):
            return deg
    return None
