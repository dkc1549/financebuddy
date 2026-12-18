from django.shortcuts import render, redirect, HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile
from django.core.exceptions import ObjectDoesNotExist


@login_required
def user_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except ObjectDoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('users:update_profile')  # Redirect to create or update profile

    return render(request, 'users/profile.html', {'profile': profile})


@login_required
def update_profile(request):
    try:
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        if request.method == 'POST':
            profile.phone_number = request.POST.get('phone_number', profile.phone_number)
            profile.address = request.POST.get('address', profile.address)
            profile.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('users:profile')

    except Exception as e:
        messages.error(request, f"An error occurred: {e}")

    return render(request, 'users/profile.html', {'profile': profile})


@login_required
def change_password(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, 'New password and confirm password do not match.')
            return redirect('users:change_password')

        if request.user.check_password(old_password):
            request.user.set_password(new_password)
            request.user.save()
            messages.success(request, 'Password changed successfully! Please log in again.')
            logout(request)  # Logout after password change
            return redirect('users:login')
        else:
            messages.error(request, 'Old password is incorrect.')

    return render(request, 'users/change_password.html')


def login_user(request):
    if request.user.is_authenticated:
        return redirect('users:profile')  # Redirect to user profile or home
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully!")
            return redirect('dashboard:overview')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "users/login.html")


def register_user(request):
    if request.user.is_authenticated:
        return redirect('users:profile')  # Redirect to user profile or home
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('users:signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('users:signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already in use.")
            return redirect('users:signup')

        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('users:login')
        except Exception as e:
            messages.error(request, f"An error occurred during registration: {e}")
            return redirect('users:signup')

    return render(request, "users/signup.html")


def logout_user(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('users:login')
