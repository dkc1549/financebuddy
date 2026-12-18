from django.contrib.auth.models import User
from django.contrib.auth.backends import ModelBackend

class EmailAuthBackend(ModelBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        try:
            user = User.objects.get(email=email)  # Look for user by email
            if user.check_password(password):  # Check if password matches
                return user
        except User.DoesNotExist:
            return None
