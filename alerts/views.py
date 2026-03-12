from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .forms import RegisterForm, UserProfileForm
from .models import UserProfile, WildfireIncident, UserAlert
from .services.wildfire import fetch_wildfire_incidents, sync_incidents_to_db
from .services.prediction import get_threat_assessment, check_user_alerts


def home(request):
    """Landing page."""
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
    """Main dashboard: map of fires, user location, threat assessment."""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)

    # Sync incidents on dashboard load (could be moved to celery/cron)
    try:
        incidents_raw = fetch_wildfire_incidents()
        if incidents_raw:
            sync_incidents_to_db(incidents_raw)
    except Exception:
        pass

    incidents = list(WildfireIncident.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
    ).order_by('-acres')[:30])

    # Attach threat assessment to each incident for table display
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

    # Check for new alerts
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
    """User settings: location, alert preferences."""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Settings saved.')
            return redirect('dashboard')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'alerts/settings.html', {'form': form, 'profile': profile})


@require_POST
def update_location(request):
    """AJAX endpoint to update user location from browser geolocation."""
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


@login_required
def alerts_list(request):
    """List of alerts sent to the user."""
    alerts = UserAlert.objects.filter(user=request.user).select_related('incident').order_by('-created_at')[:50]
    return render(request, 'alerts/alerts_list.html', {'alerts': alerts})


def about(request):
    """About WAPS - from the PDF design document."""
    return render(request, 'alerts/about.html')
