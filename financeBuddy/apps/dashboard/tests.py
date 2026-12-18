from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.finance.models import Expense, ExpenseCategory, Income, IncomeCategory, MonthlyLimit


class DashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.client.force_login(self.user)
        today = date.today()
        MonthlyLimit.objects.create(
            user=self.user,
            month_year=today.replace(day=1),
            monthly_limit=Decimal('1000.00'),
        )
        income_category = IncomeCategory.objects.create(category_name='Salary')
        expense_category = ExpenseCategory.objects.create(category_name='Food')
        Income.objects.create(user=self.user, amount=Decimal('1500.00'), category=income_category)
        Expense.objects.create(user=self.user, amount=Decimal('400.00'), category=expense_category)

    def test_overview_uses_current_month_budget_and_totals(self):
        response = self.client.get(reverse('dashboard:overview'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_income'], Decimal('1500.00'))
        self.assertEqual(response.context['total_expenses'], Decimal('400.00'))
        self.assertEqual(response.context['savings'], Decimal('1100.00'))
        self.assertEqual(response.context['budget_usage'], 40.0)
        self.assertEqual(response.context['budget_progress'], 40.0)
        self.assertEqual(response.context['budget_remaining'], Decimal('600.00'))
        self.assertEqual(list(response.context['expense_categories']), [('Food', '#e74a3b')])

    def test_analysis_pages_render(self):
        for name in ['dashboard:expense_analysis', 'dashboard:income_analysis']:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context['total'], Decimal('400.00') if 'expense' in name else Decimal('1500.00'))

    def test_overview_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('dashboard:overview'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('users:login'), response.url)
