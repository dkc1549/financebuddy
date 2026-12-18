from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.finance.models import Expense, ExpenseCategory, Income, IncomeCategory
from .models import ActivityLog


class ActivityLogTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.client.force_login(self.user)
        self.income_category = IncomeCategory.objects.create(category_name='Salary')
        self.expense_category = ExpenseCategory.objects.create(category_name='Food')

    def test_finance_actions_create_logs(self):
        income = Income.objects.create(user=self.user, amount=100, category=self.income_category)
        self.assertEqual(ActivityLog.objects.filter(user=self.user, action_type='ADD', table_name='Income').count(), 1)
        income.amount = 200
        income.save()
        self.assertEqual(ActivityLog.objects.filter(user=self.user, action_type='UPDATE', table_name='Income').count(), 1)
        income.delete()
        self.assertEqual(ActivityLog.objects.filter(user=self.user, action_type='DELETE', table_name='Income').count(), 1)

        Expense.objects.create(user=self.user, amount=50, category=self.expense_category)
        self.assertTrue(ActivityLog.objects.filter(user=self.user, table_name='Expense').exists())

    def test_list_search_and_delete(self):
        Income.objects.create(user=self.user, amount=100, category=self.income_category)
        log = ActivityLog.objects.get(user=self.user)
        response = self.client.get(reverse('logs:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Income')

        response = self.client.get(reverse('logs:index'), {'keyword': 'nothing-matches'})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Income of 100')

        self.assertEqual(self.client.get(reverse('logs:delete_log', args=[log.id])).status_code, 405)
        response = self.client.post(reverse('logs:delete_log', args=[log.id]))
        self.assertRedirects(response, reverse('logs:index'))
        self.assertFalse(ActivityLog.objects.filter(pk=log.pk).exists())
