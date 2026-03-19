from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, WildfireIncident, UserAlert, UserReportedFire, Invitation


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'city', 'state', 'latitude', 'longitude', 'notify_email', 'notify_sms', 'alert_enabled']
    search_fields = ['user__email', 'city', 'state']


@admin.register(WildfireIncident)
class WildfireIncidentAdmin(admin.ModelAdmin):
    list_display = ['name', 'acres', 'county', 'status', 'source', 'fetched_at']
    list_filter = ['status', 'source']


@admin.register(UserAlert)
class UserAlertAdmin(admin.ModelAdmin):
    list_display = ['user', 'incident', 'distance_miles', 'created_at']


@admin.register(UserReportedFire)
class UserReportedFireAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'status', 'latitude', 'longitude', 'created_at']
    list_filter = ['status']
    actions = ['mark_verified', 'mark_rejected']

    def mark_verified(self, request, queryset):
        from django.utils import timezone
        for r in queryset:
            r.status = UserReportedFire.STATUS_VERIFIED
            r.reviewed_at = timezone.now()
            r.save()
        self.message_user(request, f"Marked {queryset.count()} as verified.")
    mark_verified.short_description = "Mark as verified"

    def mark_rejected(self, request, queryset):
        from django.utils import timezone
        for r in queryset:
            r.status = UserReportedFire.STATUS_REJECTED
            r.reviewed_at = timezone.now()
            r.save()
        self.message_user(request, f"Marked {queryset.count()} as rejected.")
    mark_rejected.short_description = "Mark as rejected"


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at']
