from apps.alerts.models import Warning
from apps.notifications.models import Notification


def notifications(request):
    """Expose unread counts and recent items for the dashboard navbar."""
    if request.user.is_authenticated:
        alerts = Warning.objects.filter(user=request.user)
        notifications_qs = Notification.objects.filter(user=request.user)
        return {
            'unread_alerts_count': alerts.filter(read=False).count(),
            'unread_notifications_count': notifications_qs.filter(read=False).count(),
            'recent_alerts': alerts.order_by('-created_at')[:5],
            'recent_notifications': notifications_qs.order_by('-created_at')[:5],
        }
    return {
        'unread_alerts_count': 0,
        'unread_notifications_count': 0,
        'recent_alerts': [],
        'recent_notifications': [],
    }
