from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from . models import Warning
from django.http import JsonResponse

# Create your views here.

@login_required
def alert_list(request):
    """List all alerts for the logged-in user."""
    alerts = Warning.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'alerts/alert_list.html', {'alerts': alerts})

@login_required
def alert_detail(request, pk):
    alert = get_object_or_404(Warning, pk=pk, user=request.user)
    return render(request, 'alerts/alert_detail.html', {'alert': alert})

@login_required
def resolve_alert(request, alert_id):
    alert = get_object_or_404(Warning, id=alert_id, user=request.user)
    alert.resolved = True
    alert.save()
    return redirect('alerts:alert_list')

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