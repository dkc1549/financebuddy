from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Expense, ExpenseCategory, Income, IncomeCategory, MonthlyLimit


class FinanceLogicTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.other = User.objects.create_user('bob', 'bob@example.com', 'StrongPass!234')
        self.client.force_login(self.user)

    def test_pages_render_for_logged_in_user(self):
        urls = [
            'finance:income_list', 'finance:add_income', 'finance:expense_list',
            'finance:add_expense', 'finance:monthly_limit_list', 'finance:add_monthly_limit',
            'finance:category_list', 'finance:add_category',
            'finance:income_category_list', 'finance:add_income_category',
        ]
        for name in urls:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_income_crud_and_category_creation(self):
        response = self.client.post(reverse('finance:add_income'), {
            'amount': '1200.50', 'category': 'Salary', 'description': 'Monthly salary',
        })
        self.assertRedirects(response, reverse('finance:income_list'))
        income = Income.objects.get(user=self.user)
        self.assertEqual(income.category.category_name, 'Salary')
        self.assertEqual(str(income.amount), '1200.50')

        response = self.client.post(reverse('finance:edit_income', args=[income.pk]), {
            'amount': '1500', 'category': 'Bonus', 'description': 'Updated',
        })
        self.assertRedirects(response, reverse('finance:income_list'))
        income.refresh_from_db()
        self.assertEqual(str(income.amount), '1500.00')
        self.assertEqual(income.category.category_name, 'Bonus')
        self.assertEqual(income.description, 'Updated')

        self.assertEqual(self.client.get(reverse('finance:edit_income', args=[income.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('finance:delete_income', args=[income.pk])).status_code, 405)
        response = self.client.post(reverse('finance:delete_income', args=[income.pk]))
        self.assertRedirects(response, reverse('finance:income_list'))
        self.assertFalse(Income.objects.filter(pk=income.pk).exists())

    def test_income_rejects_invalid_amount(self):
        response = self.client.post(reverse('finance:add_income'), {
            'amount': '-5', 'category': 'Salary',
        })
        self.assertRedirects(response, reverse('finance:add_income'))
        self.assertEqual(Income.objects.count(), 0)

    def test_expense_crud_optional_description(self):
        response = self.client.post(reverse('finance:add_expense'), {
            'amount': '300', 'category': 'Food', 'description': '', 'is_emergency': 'on',
        })
        self.assertRedirects(response, reverse('finance:expense_list'))
        expense = Expense.objects.get(user=self.user)
        self.assertTrue(expense.is_emergency)
        self.assertIsNone(expense.description)

        response = self.client.post(reverse('finance:edit_expense', args=[expense.pk]), {
            'amount': '250', 'category': 'Groceries', 'description': 'Weekly',
        })
        self.assertRedirects(response, reverse('finance:expense_list'))
        expense.refresh_from_db()
        self.assertEqual(str(expense.amount), '250.00')
        self.assertEqual(expense.category.category_name, 'Groceries')
        self.assertFalse(expense.is_emergency)

        self.assertEqual(self.client.get(reverse('finance:edit_expense', args=[expense.pk])).status_code, 200)
        self.assertEqual(self.client.post(reverse('finance:delete_expense', args=[expense.pk])).status_code, 302)
        self.assertFalse(Expense.objects.filter(pk=expense.pk).exists())

    def test_user_cannot_edit_other_users_records(self):
        income = Income.objects.create(
            user=self.other, amount=100,
            category=IncomeCategory.objects.create(category_name='Other'),
        )
        self.assertEqual(self.client.post(
            reverse('finance:edit_income', args=[income.pk]), {'amount': '1', 'category': 'X'}
        ).status_code, 404)

    def test_expense_category_crud_and_delete_protection(self):
        category = ExpenseCategory.objects.create(category_name='Food')
        self.assertEqual(self.client.post(
            reverse('finance:edit_category', args=[category.pk]), {'category_name': 'Meals'}
        ).status_code, 302)
        category.refresh_from_db()
        self.assertEqual(category.category_name, 'Meals')

        Expense.objects.create(user=self.user, amount=10, category=category)
        response = self.client.post(reverse('finance:delete_category', args=[category.pk]))
        self.assertRedirects(response, reverse('finance:category_list'))
        self.assertTrue(ExpenseCategory.objects.filter(pk=category.pk).exists())

    def test_income_category_crud_and_delete_protection(self):
        category = IncomeCategory.objects.create(category_name='Salary')
        self.assertEqual(self.client.post(
            reverse('finance:edit_income_category', args=[category.pk]), {'category_name': 'Wages'}
        ).status_code, 302)
        category.refresh_from_db()
        self.assertEqual(category.category_name, 'Wages')

        Income.objects.create(user=self.user, amount=10, category=category)
        response = self.client.post(reverse('finance:delete_income_category', args=[category.pk]))
        self.assertRedirects(response, reverse('finance:income_category_list'))
        self.assertTrue(IncomeCategory.objects.filter(pk=category.pk).exists())

    def test_monthly_limit_crud(self):
        month = date.today().strftime('%Y-%m')
        response = self.client.post(reverse('finance:add_monthly_limit'), {
            'month_year': month, 'monthly_limit': '5000',
        })
        self.assertRedirects(response, reverse('finance:monthly_limit_list'))
        limit = MonthlyLimit.objects.get(user=self.user)
        self.assertEqual(str(limit.monthly_limit), '5000.00')

        response = self.client.post(reverse('finance:add_monthly_limit'), {
            'month_year': month, 'monthly_limit': '6000',
        })
        self.assertRedirects(response, reverse('finance:add_monthly_limit'))
        self.assertEqual(MonthlyLimit.objects.count(), 1)

        response = self.client.post(reverse('finance:edit_monthly_limit', args=[limit.pk]), {
            'month_year': month, 'monthly_limit': '5500',
        })
        self.assertRedirects(response, reverse('finance:monthly_limit_list'))
        limit.refresh_from_db()
        self.assertEqual(str(limit.monthly_limit), '5500.00')
        self.assertEqual(self.client.get(reverse('finance:edit_monthly_limit', args=[limit.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('finance:delete_monthly_limit', args=[limit.pk])).status_code, 405)
        self.client.post(reverse('finance:delete_monthly_limit', args=[limit.pk]))
        self.assertFalse(MonthlyLimit.objects.filter(pk=limit.pk).exists())
