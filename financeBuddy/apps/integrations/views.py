from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Integration


@login_required
def integration_list(request):
    integrations = Integration.objects.filter(user=request.user).order_by('-connected_at')
    return render(request, 'integrations/integration_list.html', {
        'integrations': integrations,
        'breadcrumbs': [{'name': 'Integrations', 'url': request.path}],
    })


@login_required
def connect_integration(request):
    return render(request, 'integrations/connect_integration.html', {
        'breadcrumbs': [
            {'name': 'Integrations', 'url': reverse('integrations:integration_list')},
            {'name': 'Connect', 'url': request.path},
        ],
    })


@require_POST
@login_required
def disconnect_integration(request, integration_id):
    integration = get_object_or_404(Integration, id=integration_id, user=request.user)
    integration.delete()
    messages.success(request, f'Disconnected {integration.provider_name}.')
    return redirect('integrations:integration_list')
