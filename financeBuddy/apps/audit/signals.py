from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.users.models import UserProfile
from .models import AuditLog


@receiver(user_logged_in)
def log_login(sender, request, user, **kwargs):
    AuditLog.objects.create(user=user, action_type='Login', action_details='User logged in.')


@receiver(user_logged_out)
def log_logout(sender, request, user, **kwargs):
    if user is not None:
        AuditLog.objects.create(user=user, action_type='Logout', action_details='User logged out.')


@receiver(post_save, sender=UserProfile)
def log_profile_update(sender, instance, created, **kwargs):
    if not created:
        AuditLog.objects.create(
            user=instance.user,
            action_type='Profile Update',
            action_details='User updated their profile.',
        )
