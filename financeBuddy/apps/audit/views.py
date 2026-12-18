from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from . models import AuditLog
from django.core.paginator import Paginator

# Create your views here.

# @login_required
# def audit_log_list(request):
#     logs = AuditLog.objects.filter(user=request.user)
#     return render(request, 'audit/audit_log_list.html', {'logs': logs})

@login_required
def audit_log_list(request):
    """List all audit logs for the logged-in user."""
    logs = AuditLog.objects.filter(user=request.user).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(logs, 10)  # Show 10 logs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'audit/audit_log_list.html', {'page_obj': page_obj})

@login_required
def audit_log_details(request, log_id):
    log = get_object_or_404(AuditLog, id=log_id, user=request.user)
    return render(request, 'audit/audit_log_details.html', {'log': log})
