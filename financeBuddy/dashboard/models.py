from django.db import models
from django.contrib.auth.models import User
from finance.models import ExpenseCategory

# Create your models here.
class ExpenseAnalysis(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    month_year = models.DateField()
    category = models.ForeignKey(ExpenseCategory, on_delete=models.CASCADE)
    total_spent = models.DecimalField(max_digits=10, decimal_places=2)
    avg_daily_spent = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'month_year', 'category')
        

