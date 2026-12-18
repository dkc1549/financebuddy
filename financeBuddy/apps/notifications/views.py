from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Notification


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'notifications/notification_list.html', {
        'notifications': notifications,
        'breadcrumbs': [{'name': 'Notifications', 'url': request.path}],
    })


@login_required
def notification_detail(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    if not notification.read:
        notification.read = True
        notification.save(update_fields=['read'])
    return render(request, 'notifications/notification_detail.html', {
        'notification': notification,
        'breadcrumbs': [
            {'name': 'Notifications', 'url': reverse('notifications:notification_list')},
            {'name': 'Details', 'url': request.path},
        ],
    })


@require_POST
@login_required
def mark_as_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.read = True
    notification.save(update_fields=['read'])
    return redirect('notifications:notification_list')
