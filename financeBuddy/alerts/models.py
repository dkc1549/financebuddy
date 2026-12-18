from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Warning(models.Model):
    STATUS_CHOICE = [
        ('BELOW_LIMIT', 'Below Limit'),
        ('NEAR_LIMIT', 'Near Limit'),
        ('OVER_LIMIT', 'Over Limit')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    week_start = models.DateField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICE)
    message = models.TextField()
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'week_start')