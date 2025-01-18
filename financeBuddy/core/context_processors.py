# core/context_processors.py
from .models import Alert, Notifications

def notifications(request):
    if request.user.is_authenticated:
        # Get unread alerts and messages
        unread_alerts_count = Alert.objects.filter(user=request.user, read=False).count()
        unread_notifications_count = Notifications.objects.filter(user=request.user, read=False).count()
    else:
        unread_alerts_count = 0
        unread_notifications_count = 0

    return {
        'unread_alerts_count': unread_alerts_count,
        'unread_notifications_count': unread_notifications_count,
    }
