from django.db import models
from django.contrib.auth.models import User
from finance.models import ExpenseCategory

# Create your models here.
class UserSetting(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    currency = models.CharField(max_length=10, default='NRP')
    notification_frequency = models.CharField(max_length=20, default='Weekly') # Daily, Weekly, Monthly
    default_categories = models.ManyToManyField(ExpenseCategory)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Settings"