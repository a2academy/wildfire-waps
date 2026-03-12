"""
WAPS models: User profiles, alert preferences, and wildfire/weather data.
"""
from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class UserProfile(models.Model):
    """Extended user profile with location and alert preferences."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_updated_at = models.DateTimeField(null=True, blank=True)

    # Alert preferences (from PDF: "when to alert based on location and how big the fire is")
    min_distance_miles = models.DecimalField(
        max_digits=6, decimal_places=2, default=25,
        help_text='Alert when fire is within this many miles'
    )
    min_acres = models.IntegerField(
        default=100,
        help_text='Only alert for fires at least this size (acres)'
    )
    alert_enabled = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} profile"


class WildfireIncident(models.Model):
    """Cached wildfire incident from CAL FIRE API."""
    incident_id = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    acres = models.IntegerField(null=True, blank=True)
    percent_contained = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=50, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    county = models.CharField(max_length=100, blank=True)
    raw_data = models.JSONField(default=dict, blank=True)
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.name} ({self.acres} acres)"


class UserAlert(models.Model):
    """Record of alerts sent to users."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='alerts')
    incident = models.ForeignKey(WildfireIncident, on_delete=models.CASCADE, null=True, blank=True)
    message = models.TextField()
    distance_miles = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    threat_direction = models.CharField(max_length=50, blank=True)  # e.g. "wind blowing toward you"
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
