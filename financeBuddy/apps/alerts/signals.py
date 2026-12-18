from decimal import Decimal

from django.db.models import Sum
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now

from apps.finance.models import Expense, MonthlyLimit
from .models import Warning


@receiver(post_save, sender=Expense)
def check_and_create_alert(sender, instance, **kwargs):
    """Create or update a spending alert after an expense is saved."""
    user = instance.user
    today = now().date()
    monthly_limit = MonthlyLimit.objects.filter(
        user=user,
        month_year__year=today.year,
        month_year__month=today.month,
    ).first()

    if not monthly_limit:
        return

    total_expenses = (
        Expense.objects.filter(
            user=user,
            date__year=today.year,
            date__month=today.month,
        ).aggregate(total=Sum('amount'))['total']
        or Decimal('0')
    )

    limit = monthly_limit.monthly_limit
    if total_expenses >= limit:
        status = 'OVER_LIMIT'
        message = 'You have exceeded your monthly spending limit!'
    elif total_expenses >= Decimal('0.9') * limit:
        status = 'NEAR_LIMIT'
        message = 'You are close to reaching your monthly spending limit.'
    elif total_expenses > 0:
        status = 'BELOW_LIMIT'
        message = 'Your expenses are within your monthly limit.'
    else:
        return

    Warning.objects.update_or_create(
        user=user,
        week_start=today,
        defaults={'status': status, 'message': message, 'read': False},
    )
