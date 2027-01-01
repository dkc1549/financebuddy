from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=50)  # e.g., Login, Password Change
    action_details = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self) -> str:
        return f"{self.user.username} - {self.action_type}"
