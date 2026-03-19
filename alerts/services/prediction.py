"""
Alert prediction logic - determines if fire is moving toward user.
Uses wind direction to predict threat direction (per PDF design).
"""
from decimal import Decimal
from math import radians, sin, cos, atan2, degrees, sqrt

from alerts.models import UserProfile, WildfireIncident, UserAlert
from alerts.services.weather import fetch_weather_for_location, parse_wind_direction
from alerts.services.notifications import send_alert_email, send_alert_sms


def haversine_miles(lat1, lon1, lat2, lon2):
    """Calculate distance in miles between two points."""
    if None in (lat1, lon1, lat2, lon2):
        return None
    R = 3959  # Earth radius in miles
    lat1, lon1, lat2, lon2 = map(radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c


def bearing_degrees(lat1, lon1, lat2, lon2):
    """Bearing from point 1 to point 2 in degrees (0-360)."""
    if None in (lat1, lon1, lat2, lon2):
        return None
    lat1, lon1, lat2, lon2 = map(radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    dlon = lon2 - lon1
    x = sin(dlon) * cos(lat2)
    y = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(dlon)
    b = degrees(atan2(x, y))
    return (b + 360) % 360


def is_wind_blowing_toward_user(fire_lat, fire_lon, user_lat, user_lon, wind_direction_deg):
    """
    Wind blows FROM wind_direction_deg. Fire is at (fire_lat, fire_lon).
    User is at (user_lat, user_lon).
    Wind blows fire toward user if wind is blowing FROM fire TOWARD user.
    So wind direction (from) should be roughly opposite to bearing from user to fire.
    Bearing from fire to user = direction from fire toward user.
    Wind FROM that direction would blow fire toward user.
    """
    if wind_direction_deg is None:
        return None  # Unknown
    bearing_fire_to_user = bearing_degrees(fire_lat, fire_lon, user_lat, user_lon)
    if bearing_fire_to_user is None:
        return None
    # Wind from direction X blows toward (X+180) % 360
    wind_toward = (wind_direction_deg + 180) % 360
    diff = abs(wind_toward - bearing_fire_to_user)
    if diff > 180:
        diff = 360 - diff
    # Within ~60 degrees = wind is blowing fire toward user
    return diff < 60


def get_threat_assessment(user_profile, incident):
    """
    Assess threat for a user given an incident.
    Returns dict with distance, wind_toward_user, alert_recommended, message.
    """
    up = user_profile
    inc = incident
    if not up.latitude or not up.longitude or not inc.latitude or not inc.longitude:
        return {
            'distance_miles': None,
            'wind_toward_user': None,
            'alert_recommended': False,
            'message': 'Location data missing.',
        }

    dist = haversine_miles(up.latitude, up.longitude, inc.latitude, inc.longitude)
    if dist is None:
        return {'distance_miles': None, 'wind_toward_user': None, 'alert_recommended': False, 'message': 'Could not compute distance.'}

    weather = fetch_weather_for_location(float(inc.latitude), float(inc.longitude))
    wind_deg = parse_wind_direction(weather.get('wind_direction') or weather.get('wind_speed'))
    wind_toward = is_wind_blowing_toward_user(
        float(inc.latitude), float(inc.longitude),
        float(up.latitude), float(up.longitude),
        wind_deg,
    )

    within_distance = dist <= float(up.min_distance_miles)
    meets_size = (inc.acres or 0) >= up.min_acres
    alert_recommended = up.alert_enabled and within_distance and meets_size
    if wind_toward:
        alert_recommended = alert_recommended or (within_distance and meets_size)

    msg_parts = []
    if within_distance:
        msg_parts.append(f"Fire is {dist:.1f} miles away (within your {up.min_distance_miles} mile threshold).")
    else:
        msg_parts.append(f"Fire is {dist:.1f} miles away.")
    if wind_toward is True:
        msg_parts.append("Wind may be blowing the fire toward your location.")
    elif wind_toward is False:
        msg_parts.append("Wind does not appear to be blowing the fire toward you.")
    else:
        msg_parts.append("Wind direction unknown.")

    return {
        'distance_miles': round(dist, 2),
        'wind_toward_user': wind_toward,
        'alert_recommended': alert_recommended,
        'message': ' '.join(msg_parts),
        'weather': weather,
    }


def check_user_alerts(user):
    """
    Check all active incidents for a user and create UserAlert records if warranted.
    Called when user visits dashboard or via periodic task.
    """
    try:
        profile = user.profile
    except UserProfile.DoesNotExist:
        return []

    if not profile.latitude or not profile.longitude or not profile.alert_enabled:
        return []

    incidents = WildfireIncident.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
    ).exclude(status__icontains='contained')[:50]

    alerts_created = []
    for inc in incidents:
        if (inc.acres or 0) < profile.min_acres:
            continue
        assessment = get_threat_assessment(profile, inc)
        if assessment['alert_recommended']:
            # Avoid duplicate recent alerts for same incident
            if UserAlert.objects.filter(user=user, incident=inc).exists():
                continue
            alert = UserAlert.objects.create(
                user=user,
                incident=inc,
                message=assessment['message'],
                distance_miles=assessment['distance_miles'],
                threat_direction='Wind toward you' if assessment['wind_toward_user'] else '',
            )
            alerts_created.append(alert)
            try:
                profile = user.profile
                if profile.notify_email:
                    send_alert_email(user, alert)
                if profile.notify_sms:
                    send_alert_sms(user, alert)
            except Exception:
                pass
    return alerts_created
