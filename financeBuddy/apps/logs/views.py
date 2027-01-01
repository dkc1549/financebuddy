from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import ActivityLog


@login_required
def activity_log(request):
    logs = ActivityLog.objects.filter(user=request.user).order_by('-action_timestamp')
    keyword = request.GET.get('keyword', '').strip()
    if keyword:
        logs = logs.filter(
            Q(action_type__icontains=keyword)
            | Q(table_name__icontains=keyword)
            | Q(description__icontains=keyword)
        )

    paginator = Paginator(logs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'logs/log_list.html', {
        'logs': page_obj,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'keyword': keyword,
        'breadcrumbs': [{'name': 'Activity Logs', 'url': request.path}],
    })


@require_POST
@login_required
def delete_log(request, log_id):
    log = get_object_or_404(ActivityLog, id=log_id, user=request.user)
    log.delete()
    messages.success(request, 'Activity log deleted.')
    return redirect('logs:index')
