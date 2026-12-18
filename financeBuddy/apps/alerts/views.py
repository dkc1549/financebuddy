from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Warning


@login_required
def alert_list(request):
    """List the current user's alerts with filtering and pagination."""
    alerts = Warning.objects.filter(user=request.user).order_by('-created_at')

    status_filter = request.GET.get('status')
    read_filter = request.GET.get('read')

    if status_filter:
        alerts = alerts.filter(status=status_filter)

    if read_filter in ('true', 'false'):
        alerts = alerts.filter(read=(read_filter == 'true'))

    paginator = Paginator(alerts, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'alerts': page_obj,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'unread_count': Warning.objects.filter(user=request.user, read=False).count(),
        'status_choices': Warning.STATUS_CHOICE,
        'current_status': status_filter,
        'current_read': read_filter,
    }
    return render(request, 'alerts/alert_list.html', context)


@login_required
def alert_detail(request, pk):
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    if not alert.read:
        alert.read = True
        alert.save(update_fields=['read'])
    return render(request, 'alerts/alert_detail.html', {'alert': alert})


@require_POST
@login_required
def resolve_alert(request, alert_id):
    alert = get_object_or_404(Warning, id=alert_id, user=request.user)
    alert.read = True
    alert.save(update_fields=['read'])
    messages.success(request, 'Alert marked as resolved.')
    return redirect('alerts:index')


@require_POST
@login_required
def manage_alert(request, pk):
    """Handle mark-read, resolve, and delete actions for a single alert."""
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    action = request.POST.get('action')

    if action not in ('read', 'resolve', 'delete'):
        return HttpResponseBadRequest('Invalid action')

    if action in ('read', 'resolve'):
        alert.read = True
        alert.save(update_fields=['read'])
    else:
        alert.delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'message': f'Alert {action} successfully'})

    messages.success(request, f'Alert {action} successfully')
    return redirect('alerts:index')


@require_POST
@login_required
def bulk_alert_actions(request):
    """Apply an action to multiple selected alerts."""
    selected_alerts = request.POST.getlist('selected_alerts')
    action = request.POST.get('bulk_action')

    if not selected_alerts or action not in ('mark_read', 'mark_unread', 'delete'):
        messages.error(request, 'No alerts selected or invalid action.')
        return redirect('alerts:index')

    alerts = Warning.objects.filter(pk__in=selected_alerts, user=request.user)
    if action == 'mark_read':
        alerts.update(read=True)
    elif action == 'mark_unread':
        alerts.update(read=False)
    else:
        alerts.delete()

    messages.success(request, f'Bulk action "{action}" completed successfully.')
    return redirect('alerts:index')


@require_POST
@login_required
def mark_alert_read(request, pk):
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    if not alert.read:
        alert.read = True
        alert.save(update_fields=['read'])
    return JsonResponse({'message': 'Alert marked as read'})


@require_POST
@login_required
def delete_alert(request, pk):
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    alert.delete()
    return JsonResponse({'message': 'Alert deleted successfully'})
