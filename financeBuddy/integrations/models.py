from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Integration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    provider_name = models.CharField(max_length=100)  # e.g., Google Calendar
    access_token = models.TextField()
    connected_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.provider_name}"
