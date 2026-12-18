from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now
from finance.models import Expense, MonthlyLimit
from .models import Warning

@receiver(post_save, sender=Expense)
def check_and_create_alert(sender, instance, **kwargs):
    """ Check expenses and create alerts automatically """
    user = instance.user
    today = now().date()
    monthly_limit = MonthlyLimit.objects.filter(user=user, month_year__year=today.year, month_year__month=today.month).first()
    
    if not monthly_limit:
        return  # No limit set, so no alert needed

    total_expenses = user.expense_set.filter(created_at__year=today.year, created_at__month=today.month).aggregate(models.Sum('amount'))['amount__sum'] or 0

    if total_expenses >= monthly_limit.monthly_limit:
        status = "OVER_LIMIT"
        message = "You have exceeded your monthly spending limit!"
    elif total_expenses >= 0.9 * monthly_limit.monthly_limit:
        status = "NEAR_LIMIT"
        message = "You are close to reaching your monthly spending limit."
    elif total_expenses < 0.5 * monthly_limit.monthly_limit:
        status = "BELOW_LIMIT"
        message = "Your expenses are well within your monthly limit."
    else:
        return  # No need to create an alert

    Warning.objects.update_or_create(
        user=user,
        week_start=today,
        defaults={"status": status, "message": message, "read": False}
    )
