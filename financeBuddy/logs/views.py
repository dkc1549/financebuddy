from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import ActivityLog

# Create your views here.

@login_required
def activity_log(request):
    logs = ActivityLog.objects.filter(user=request.user)
    return render(request, 'logs/activity_log.html', {'logs': logs})

@login_required
def delete_log(request, log_id):
    log = get_object_or_404(ActivityLog, id = log_id, user = request.user)
    log.delete()
    return redirect('logs:activity_log')