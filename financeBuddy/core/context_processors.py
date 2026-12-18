# core/context_processors.py
from alerts.models import Warning as CustomWarning
from notifications.models import Notification

def notifications(request):
    if request.user.is_authenticated:
        # Get unread alerts and messages
        # unread_alerts_count = CustomWarning.objects.filter(user=request.user, read=False).count()
        unread_alerts_count = CustomWarning.objects.filter(user=request.user).count()
        # unread_notifications_count = Notification.objects.filter(user=request.user, read=False).count()
        unread_notifications_count = Notification.objects.filter(user=request.user).count()
    else:
        unread_alerts_count = 0
        unread_notifications_count = 0

    return {
        'unread_alerts_count': unread_alerts_count,
        'unread_notifications_count': unread_notifications_count,
    }
