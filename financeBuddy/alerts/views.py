from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from .models import Warning

@login_required
def alert_list(request):
    """
    List all alerts with filtering, sorting, and pagination
    """
    # Initialize queryset
    alerts = Warning.objects.filter(user=request.user).order_by('-created_at')
    
    # Filtering
    status_filter = request.GET.get('status')
    read_filter = request.GET.get('read')
    
    if status_filter:
        alerts = alerts.filter(status=status_filter)
    
    if read_filter:
        alerts = alerts.filter(read=(read_filter.lower() == 'true'))

    # Pagination
    paginator = Paginator(alerts, 15)  # 15 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistics
    unread_count = Warning.objects.filter(user=request.user, read=False).count()

    context = {
        'alerts': page_obj,
        'unread_count': unread_count,
        'status_choices': Warning.STATUS_CHOICE,
        'current_status': status_filter,
        'current_read': read_filter,
    }
    return render(request, 'alerts/alert_list.html', context)

@login_required
def alert_detail(request, pk):
    """
    Display detailed view of a single alert
    """
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    
    # Mark as read when viewing details
    if not alert.read:
        alert.read = True
        alert.save()

    return render(request, 'alerts/alert_detail.html', {'alert': alert})

@login_required
def resolve_alert(request, alert_id):
    alert = get_object_or_404(Warning, id=alert_id, user=request.user)
    alert.resolved = True
    alert.save()
    return redirect('alerts:alert_list')

@login_required
def manage_alert(request, pk):
    """
    Combined view for resolving, marking read, and deleting alerts
    Handles both AJAX and regular form submissions
    """
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    action = request.POST.get('action')

    # Validate action parameter
    valid_actions = ['read', 'resolve', 'delete']
    if not action or action not in valid_actions:
        return HttpResponseBadRequest("Invalid action")

    # Process actions
    if action == 'read' and not alert.read:
        alert.read = True
        alert.save()
    elif action == 'resolve' and not alert.resolved:
        alert.resolved = True
        alert.save()
    elif action == 'delete':
        alert.delete()

    # Handle AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'Alert {action} successfully'
        })

    # Handle regular form submissions
    messages.success(request, f'Alert {action} successfully')
    return redirect('alert_list')

@login_required
def bulk_alert_actions(request):
    """
    Handle bulk actions on multiple alerts
    """
    if request.method == 'POST':
        selected_alerts = request.POST.getlist('selected_alerts')
        action = request.POST.get('bulk_action')

        if not selected_alerts or not action:
            messages.error(request, "No alerts selected or invalid action")
            return redirect('alert_list')

        alerts = Warning.objects.filter(
            pk__in=selected_alerts,
            user=request.user
        )

        if action == 'mark_read':
            alerts.update(read=True)
        elif action == 'mark_unread':
            alerts.update(read=False)
        elif action == 'delete':
            alerts.delete()

        messages.success(request, f'Bulk action "{action}" completed successfully')
    
    return redirect('alert_list')

@login_required
def mark_alert_read(request, pk):
    """Mark an alert as read."""
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    alert.read = True
    alert.save()
    return JsonResponse({'message': 'Alert marked as read'})

@login_required
def delete_alert(request, pk):
    """Delete an alert (AJAX call)."""
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    alert.delete()
    return JsonResponse({'message': 'Alert deleted successfully'})