"""Send email/SMS notifications for wildfire alerts."""
from django.core.mail import send_mail
from django.conf import settings


def send_alert_email(user, alert):
    """Send wildfire alert via email if user has notify_email enabled."""
    try:
        profile = user.profile
    except Exception:
        return False
    if not profile.notify_email or not user.email:
        return False
    subject = f"WAPS Alert: {alert.incident.name if alert.incident else 'Wildfire'} near you"
    body = alert.message
    if alert.incident:
        body += f"\n\nFire: {alert.incident.name}"
        body += f"\nAcres: {alert.incident.acres or 'Unknown'}"
        body += f"\nStatus: {alert.incident.status or 'Active'}"
    try:
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=True,
        )
        return True
    except Exception:
        return False


def send_alert_sms(user, alert):
    """Placeholder for SMS - requires Twilio or similar integration."""
    # TODO: Integrate Twilio when notify_sms is enabled
    return False
