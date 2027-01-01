from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import UserProfile


@login_required
def user_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'users/profile.html', {
        'profile': profile,
        'breadcrumbs': [{'name': 'Profile', 'url': request.path}],
    })


@login_required
def update_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.phone_number = request.POST.get('phone_number', '').strip() or None
        profile.address = request.POST.get('address', '').strip() or None

        dob = request.POST.get('date_of_birth', '').strip()
        if dob:
            parsed = parse_date(dob)
            if not parsed:
                messages.error(request, 'Please enter a valid date of birth.')
                return redirect('users:profile')
            profile.date_of_birth = parsed
        else:
            profile.date_of_birth = None

        if request.FILES.get('profile_picture'):
            profile.profile_picture = request.FILES['profile_picture']

        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('users:profile')

    return redirect('users:profile')


@login_required
def change_password(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not request.user.check_password(old_password):
            messages.error(request, 'Old password is incorrect.')
        elif new_password != confirm_password:
            messages.error(request, 'New password and confirm password do not match.')
        else:
            try:
                validate_password(new_password, user=request.user)
            except ValidationError as exc:
                for error in exc.messages:
                    messages.error(request, error)
            else:
                request.user.set_password(new_password)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, 'Password changed successfully!')
                return redirect('users:profile')

    return render(request, 'users/change_password.html', {
        'breadcrumbs': [{'name': 'Change Password', 'url': request.path}],
    })


def login_user(request):
    if request.user.is_authenticated:
        return redirect('dashboard:overview')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Logged in successfully!')
            next_url = request.GET.get('next') or request.POST.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard:overview')
        messages.error(request, 'Invalid email or password.')

    return render(request, 'users/login.html')


def register_user(request):
    if request.user.is_authenticated:
        return redirect('dashboard:overview')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirmPassword', '')

        if not username or not email or not password:
            messages.error(request, 'Username, email, and password are required.')
            return redirect('users:signup')

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, 'Please enter a valid email address.')
            return redirect('users:signup')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('users:signup')

        if User.objects.filter(username__iexact=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('users:signup')

        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already in use.')
            return redirect('users:signup')

        try:
            validate_password(password, user=User(username=username, email=email))
        except ValidationError as exc:
            for error in exc.messages:
                messages.error(request, error)
            return redirect('users:signup')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, 'Account created successfully! Please log in.')
        return redirect('users:login')

    return render(request, 'users/signup.html')


@require_POST
def logout_user(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('users:login')
