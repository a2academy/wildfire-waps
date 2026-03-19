"""
Wildfire data service - fetches from CAL FIRE API.
Data source: https://www.fire.ca.gov/incidents
"""
import requests
from decimal import Decimal
from datetime import datetime
from django.conf import settings

from alerts.models import WildfireIncident


def fetch_wildfire_incidents(year=None, inactive=False):
    """
    Fetch wildfire incidents from CAL FIRE API.
    https://www.fire.ca.gov/umbraco/Api/IncidentApi/GetIncidents
    """
    url = settings.WILDFIRE_API_URL
    params = {}
    if year:
        params['year'] = year
    if inactive is not None:
        params['inactive'] = str(inactive).lower()

    try:
        resp = requests.get(url, params=params or None, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else data.get('Incidents', [])
    except (requests.RequestException, ValueError) as e:
        return []


def _parse_incident(raw):
    """Parse raw API response into incident dict."""
    inc = raw if isinstance(raw, dict) else {}
    lat = inc.get('Latitude') or inc.get('lat')
    lon = inc.get('Longitude') or inc.get('lon')
    try:
        lat = Decimal(str(lat)) if lat else None
        lon = Decimal(str(lon)) if lon else None
    except (TypeError, ValueError):
        lat = lon = None

    started = inc.get('Started') or inc.get('StartedDateTime')
    if started:
        try:
            if isinstance(started, str) and 'T' in started:
                started = datetime.fromisoformat(started.replace('Z', '+00:00'))
            elif isinstance(started, str):
                started = datetime.strptime(started[:10], '%Y-%m-%d')
        except (ValueError, TypeError):
            started = None
    else:
        started = None

    acres = inc.get('AcresBurned') or inc.get('Acres') or inc.get('acres')
    try:
        acres = int(float(acres)) if acres is not None else None
    except (TypeError, ValueError):
        acres = None

    pct = inc.get('PercentContained') or inc.get('percentContained')
    try:
        pct = int(float(pct)) if pct is not None else None
    except (TypeError, ValueError):
        pct = None

    inc_id = str(inc.get('IncidentId') or inc.get('Id') or inc.get('incidentId') or '')
    return {
        'incident_id': inc_id,
        'name': inc.get('Name') or inc.get('IncidentName') or 'Unknown',
        'latitude': lat,
        'longitude': lon,
        'acres': acres,
        'percent_contained': pct,
        'status': inc.get('Status') or inc.get('status') or '',
        'started_at': started,
        'county': inc.get('County') or inc.get('county') or '',
        'raw_data': inc,
    }


def sync_incidents_to_db(incidents=None):
    """Sync incidents to database. If incidents is None, fetch from API."""
    if incidents is None:
        incidents = fetch_wildfire_incidents()
    created = updated = 0
    for raw in incidents:
        parsed = _parse_incident(raw)
        if not parsed.get('incident_id'):
            continue
        obj, was_created = WildfireIncident.objects.update_or_create(
            incident_id=parsed['incident_id'],
            defaults={
                'name': parsed['name'],
                'latitude': parsed['latitude'],
                'longitude': parsed['longitude'],
                'acres': parsed['acres'],
                'percent_contained': parsed['percent_contained'],
                'status': parsed['status'],
                'started_at': parsed['started_at'],
                'county': parsed['county'],
                'raw_data': parsed['raw_data'],
                'source': 'calfire',
            },
        )
        if was_created:
            created += 1
        else:
            updated += 1
    return {'created': created, 'updated': updated}
