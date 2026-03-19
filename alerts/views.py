from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.utils import timezone
from decimal import Decimal
import secrets
import json

from .forms import RegisterForm, UserProfileForm, ReportFireForm
from .models import UserProfile, WildfireIncident, UserAlert, UserReportedFire, Invitation
from .services.wildfire import fetch_wildfire_incidents, sync_incidents_to_db
from .services.prediction import get_threat_assessment, check_user_alerts
from .services.geocode import geocode_address


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'alerts/home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created. Set your location and alert preferences.')
            return redirect('settings')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'alerts/register.html', {'form': form})


@login_required
def dashboard(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)

    try:
        incidents_raw = fetch_wildfire_incidents()
        if incidents_raw:
            sync_incidents_to_db(incidents_raw)
    except Exception:
        pass

    incidents = list(WildfireIncident.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
    ).order_by('-acres')[:100])

    assessments = []
    if profile.latitude and profile.longitude:
        for inc in incidents:
            if (inc.acres or 0) >= profile.min_acres:
                a = get_threat_assessment(profile, inc)
                inc.threat_assessment = a
                assessments.append({'incident': inc, 'assessment': a})
            else:
                inc.threat_assessment = None
    else:
        for inc in incidents:
            inc.threat_assessment = None

    check_user_alerts(request.user)
    recent_alerts = UserAlert.objects.filter(user=request.user).select_related('incident')[:10]

    return render(request, 'alerts/dashboard.html', {
        'profile': profile,
        'incidents': incidents,
        'assessments': assessments,
        'recent_alerts': recent_alerts,
    })


@login_required
def settings_view(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            # Geocode if city/state/country provided but no coords
            lat = form.cleaned_data.get('latitude')
            lon = form.cleaned_data.get('longitude')
            if (not lat or not lon) and (form.cleaned_data.get('city') or form.cleaned_data.get('state')):
                glat, glon = geocode_address(
                    form.cleaned_data.get('country', ''),
                    form.cleaned_data.get('state', ''),
                    form.cleaned_data.get('city', ''),
                )
                if glat and glon:
                    profile.latitude = Decimal(str(glat))
                    profile.longitude = Decimal(str(glon))
                    profile.save()
            messages.success(request, 'Settings saved.')
            return redirect('dashboard')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'alerts/settings.html', {'form': form, 'profile': profile})


@require_POST
def update_location(request):
    if not request.user.is_authenticated:
        return JsonResponse({'ok': False, 'error': 'Not authenticated'}, status=401)
    try:
        lat = float(request.POST.get('lat'))
        lon = float(request.POST.get('lon'))
    except (TypeError, ValueError):
        return JsonResponse({'ok': False, 'error': 'Invalid lat/lon'}, status=400)

    profile, _ = UserProfile.objects.get_or_create(user=request.user, defaults={})
    profile.latitude = lat
    profile.longitude = lon
    profile.save()
    return JsonResponse({'ok': True})


@require_GET
def api_geocode(request):
    """Geocode address to lat/lon."""
    country = request.GET.get('country', '')
    state = request.GET.get('state', '')
    city = request.GET.get('city', '')
    lat, lon = geocode_address(country, state, city)
    if lat and lon:
        return JsonResponse({'ok': True, 'lat': lat, 'lon': lon})
    return JsonResponse({'ok': False, 'error': 'Could not geocode'})


@require_GET
def api_incidents(request):
    """JSON API for incidents - used by map and search/filter."""
    qs = WildfireIncident.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
    )

    # Filters
    name = request.GET.get('name', '').strip()
    if name:
        qs = qs.filter(Q(name__icontains=name) | Q(county__icontains=name))
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status__icontains=status)
    severity = request.GET.get('severity', '').strip()
    if severity:
        if severity == 'critical':
            qs = qs.filter(acres__gte=100000)
        elif severity == 'high':
            qs = qs.filter(acres__gte=10000, acres__lt=100000)
        elif severity == 'medium':
            qs = qs.filter(acres__gte=1000, acres__lt=10000)
        elif severity == 'low':
            qs = qs.filter(acres__lt=1000)
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(started_at__date__gte=start_date)
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(started_at__date__lte=end_date)

    incidents = list(qs.order_by('-acres')[:200].values(
        'id', 'incident_id', 'name', 'latitude', 'longitude', 'acres',
        'percent_contained', 'status', 'county', 'started_at', 'source'
    ))
    for inc in incidents:
        inc['started_at'] = inc['started_at'].isoformat() if inc.get('started_at') else None
        inc['latitude'] = float(inc['latitude']) if inc['latitude'] else None
        inc['longitude'] = float(inc['longitude']) if inc['longitude'] else None
        a = inc.get('acres') or 0
        inc['severity'] = 'critical' if a >= 100000 else 'high' if a >= 10000 else 'medium' if a >= 1000 else 'low'

    return JsonResponse({'incidents': incidents})


@login_required
def alerts_list(request):
    alerts = UserAlert.objects.filter(user=request.user).select_related('incident').order_by('-created_at')[:50]
    return render(request, 'alerts/alerts_list.html', {'alerts': alerts})


def about(request):
    return render(request, 'alerts/about.html')


def donate(request):
    return render(request, 'alerts/donate.html')


@login_required
def report_fire(request):
    if request.method == 'POST':
        form = ReportFireForm(request.POST)
        if form.is_valid():
            UserReportedFire.objects.create(
                user=request.user,
                name=form.cleaned_data['name'],
                latitude=form.cleaned_data['latitude'],
                longitude=form.cleaned_data['longitude'],
                description=form.cleaned_data.get('description', ''),
            )
            messages.success(request, 'Report submitted. Our team will verify it before displaying on the map.')
            return redirect('dashboard')
    else:
        form = ReportFireForm()
    return render(request, 'alerts/report_fire.html', {'form': form})


@login_required
def invite(request):
    invite_obj = None
    if request.method == 'POST':
        code = secrets.token_urlsafe(16)
        invite_obj = Invitation.objects.create(
            user=request.user,
            code=code,
            expires_at=timezone.now() + timezone.timedelta(days=7),
        )
    else:
        invite_obj = Invitation.objects.filter(user=request.user).order_by('-created_at').first()

    invite_url = ''
    if invite_obj:
        invite_url = request.build_absolute_uri(f'/register/?ref={invite_obj.code}')
    return render(request, 'alerts/invite.html', {'invite_url': invite_url})


def map_view(request):
    """Full-page interactive map with filters."""
    try:
        incidents_raw = fetch_wildfire_incidents()
        if incidents_raw:
            sync_incidents_to_db(incidents_raw)
    except Exception:
        pass
    return render(request, 'alerts/map.html')


def patterns(request):
    """Data visualizations and patterns."""
    from collections import defaultdict
    incidents = WildfireIncident.objects.filter(latitude__isnull=False).values('acres', 'started_at')
    by_month = defaultdict(lambda: {'count': 0, 'acres': 0})
    for inc in incidents:
        st = inc.get('started_at')
        key = st.strftime('%Y-%m') if st and hasattr(st, 'strftime') else (str(st)[:7] if st else None)
        if key:
            by_month[key]['count'] += 1
            by_month[key]['acres'] += inc.get('acres') or 0
    chart_data = [{'month': k, 'count': v['count'], 'acres': v['acres']} for k, v in sorted(by_month.items())]
    return render(request, 'alerts/patterns.html', {'chart_data': json.dumps(chart_data)})
