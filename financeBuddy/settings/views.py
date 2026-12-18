from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from . models import UserSetting

# Create your views here.

@login_required
def user_settings(request):
    settings = UserSetting.objects.get(user=request.user)
    return render(request, 'settings/user_settings.html', {'settings': settings})

@login_required
def update_settings(request):
    settings = UserSetting.objects.get(user=request.user)
    if request.method == 'POST':
        settings.currency = request.POST['currency']
        settings.notification_frequency = request.POST['notification_frequency']
        settings.save()
        return redirect('settings:user_settings')
    return render(request, 'settings/update_settings.html', {'settings': settings})