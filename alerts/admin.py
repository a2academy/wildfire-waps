from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, WildfireIncident, UserAlert


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'latitude', 'longitude', 'min_distance_miles', 'alert_enabled']
    search_fields = ['user__email']


@admin.register(WildfireIncident)
class WildfireIncidentAdmin(admin.ModelAdmin):
    list_display = ['name', 'acres', 'county', 'status', 'fetched_at']
    list_filter = ['status']


@admin.register(UserAlert)
class UserAlertAdmin(admin.ModelAdmin):
    list_display = ['user', 'incident', 'distance_miles', 'created_at']
