from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile

# Create your views here.
@login_required
def user_profile(request):
    profile = UserProfile.objects.get(user=request.user)
    return render(request, 'users/profile.html', {'profile': profile})

@login_required
def update_profile(request):
    profile = UserProfile.objects.get(user=request.user)
    if request.method == 'POST':
        profile.phone_number = request.POST['phone_number']
        profile.address = request.POST['address']
        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('users:user_profile')

    return render(request, 'users/update_profile.html', {'profile': profile})

@login_required
def change_password(request):
    if request.method == 'POST':
        old_password = request.POST['old_password']
        new_password = request.POST['new_password']
        if request.user.check_password(old_password):
            request.user.set_password(new_password)
            request.user.save()
            messages.success(request, 'Password changed successfully!')         
            return redirect('users:user_profile')
        else:
            messages.error(request, 'Old password is incorrect.')
        
    return render(request, 'users/change_password.html')
