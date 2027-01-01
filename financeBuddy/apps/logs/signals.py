from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.finance.models import Expense, Income
from .models import ActivityLog


def _log(user, action_type, table_name, record_id, description):
    ActivityLog.objects.create(
        user=user,
        action_type=action_type,
        table_name=table_name,
        record_id=record_id,
        description=description,
    )


@receiver(post_save, sender=Income)
def log_income_save(sender, instance, created, **kwargs):
    _log(
        instance.user,
        'ADD' if created else 'UPDATE',
        'Income',
        instance.pk,
        f'Income of {instance.amount} ({instance.category})',
    )


@receiver(post_delete, sender=Income)
def log_income_delete(sender, instance, **kwargs):
    _log(instance.user, 'DELETE', 'Income', instance.pk, f'Income of {instance.amount} deleted')


@receiver(post_save, sender=Expense)
def log_expense_save(sender, instance, created, **kwargs):
    _log(
        instance.user,
        'ADD' if created else 'UPDATE',
        'Expense',
        instance.pk,
        f'Expense of {instance.amount} ({instance.category})',
    )


@receiver(post_delete, sender=Expense)
def log_expense_delete(sender, instance, **kwargs):
    _log(instance.user, 'DELETE', 'Expense', instance.pk, f'Expense of {instance.amount} deleted')
