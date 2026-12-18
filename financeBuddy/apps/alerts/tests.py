from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.finance.models import Expense, ExpenseCategory, MonthlyLimit
from .models import Warning


class AlertFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.client.force_login(self.user)
        today = date.today()
        MonthlyLimit.objects.create(
            user=self.user,
            month_year=today.replace(day=1),
            monthly_limit=100,
        )
        self.category = ExpenseCategory.objects.create(category_name='Food')

    def test_expense_creates_and_updates_alert(self):
        Expense.objects.create(user=self.user, amount=50, category=self.category)
        alert = Warning.objects.get(user=self.user)
        self.assertEqual(alert.status, 'BELOW_LIMIT')

        Expense.objects.create(user=self.user, amount=45, category=self.category)
        alert.refresh_from_db()
        self.assertEqual(alert.status, 'NEAR_LIMIT')

        Expense.objects.create(user=self.user, amount=10, category=self.category)
        alert.refresh_from_db()
        self.assertEqual(alert.status, 'OVER_LIMIT')

    def test_alert_list_detail_and_actions(self):
        Expense.objects.create(user=self.user, amount=120, category=self.category)
        alert = Warning.objects.get(user=self.user)

        for url in [reverse('alerts:index'), reverse('alerts:alert_list')]:
            self.assertEqual(self.client.get(url).status_code, 200)

        response = self.client.get(reverse('alerts:detail', args=[alert.pk]))
        self.assertEqual(response.status_code, 200)
        alert.refresh_from_db()
        self.assertTrue(alert.read)

        alert.read = False
        alert.save(update_fields=['read'])
        response = self.client.post(reverse('alerts:mark_alert_read', args=[alert.pk]))
        self.assertEqual(response.status_code, 200)
        alert.refresh_from_db()
        self.assertTrue(alert.read)

        response = self.client.post(reverse('alerts:manage_alert', args=[alert.pk]), {'action': 'delete'})
        self.assertRedirects(response, reverse('alerts:index'))
        self.assertFalse(Warning.objects.filter(pk=alert.pk).exists())

    def test_bulk_actions_require_post(self):
        Expense.objects.create(user=self.user, amount=120, category=self.category)
        alert = Warning.objects.get(user=self.user)
        self.assertEqual(self.client.get(reverse('alerts:bulk_alert_actions')).status_code, 405)
        response = self.client.post(reverse('alerts:bulk_alert_actions'), {
            'selected_alerts': [alert.pk], 'bulk_action': 'mark_read',
        })
        self.assertRedirects(response, reverse('alerts:index'))
        alert.refresh_from_db()
        self.assertTrue(alert.read)
