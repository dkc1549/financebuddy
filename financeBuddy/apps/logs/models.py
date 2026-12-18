from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('ADD', 'Add'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=10, choices=ACTION_CHOICES)
    table_name = models.CharField(max_length=50)
    record_id = models.IntegerField()
    action_timestamp = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
