from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.finance.models import ExpenseCategory
from .models import UserSetting

VALID_FREQUENCIES = ('Daily', 'Weekly', 'Monthly')


@login_required
def user_settings(request):
    user_setting, _ = UserSetting.objects.get_or_create(user=request.user)
    return render(request, 'settings/user_settings.html', {
        'settings': user_setting,
        'categories': ExpenseCategory.objects.all().order_by('category_name'),
        'frequencies': VALID_FREQUENCIES,
        'breadcrumbs': [{'name': 'Settings', 'url': request.path}],
    })


@require_POST
@login_required
def update_settings(request):
    user_setting, _ = UserSetting.objects.get_or_create(user=request.user)
    currency = request.POST.get('currency', '').strip().upper()
    frequency = request.POST.get('notification_frequency', '')

    if not currency:
        messages.error(request, 'Currency is required.')
        return redirect('settings:user_settings')
    if frequency not in VALID_FREQUENCIES:
        messages.error(request, 'Please choose a valid notification frequency.')
        return redirect('settings:user_settings')

    user_setting.currency = currency[:10]
    user_setting.notification_frequency = frequency
    user_setting.save()

    category_ids = request.POST.getlist('default_categories')
    user_setting.default_categories.set(
        ExpenseCategory.objects.filter(pk__in=category_ids)
    )

    messages.success(request, 'Settings updated successfully.')
    return redirect('settings:user_settings')
