from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from . models import Warning

# Create your views here.

@login_required
def alert_list(request):
    alerts = Warning.objects.filter(user=request.user)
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