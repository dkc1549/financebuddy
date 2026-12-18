from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.finance.models import Expense, ExpenseCategory, Income, IncomeCategory


class ReportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.client.force_login(self.user)
        self.expense_category = ExpenseCategory.objects.create(category_name='Food')
        self.income_category = IncomeCategory.objects.create(category_name='Salary')
        Expense.objects.create(user=self.user, amount=100, category=self.expense_category)
        Income.objects.create(user=self.user, amount=500, category=self.income_category)

    def test_report_pages_render(self):
        self.assertEqual(self.client.get(reverse('reports:index')).status_code, 200)
        self.assertEqual(self.client.get(reverse('reports:generate_report')).status_code, 200)

    def test_generate_report_redirects_with_filters(self):
        response = self.client.post(reverse('reports:generate_report'), {
            'report_type': 'expense',
            'format': 'csv',
            'start_date': '2020-01-01',
            'end_date': '2099-12-31',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('/reports/download/csv/expense/', response.url)
        follow = self.client.get(response.url)
        self.assertEqual(follow.status_code, 200)
        self.assertIn('text/csv', follow['Content-Type'])

    def test_download_formats(self):
        cases = [
            ('csv', 'expense', 'text/csv'),
            ('excel', 'income', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
            ('pdf', 'category', 'application/pdf'),
        ]
        for file_type, model_type, content_type in cases:
            with self.subTest(file_type=file_type, model_type=model_type):
                response = self.client.get(reverse('reports:download_report', args=[file_type, model_type]))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response['Content-Type'], content_type)

    def test_invalid_download_returns_400(self):
        self.assertEqual(self.client.get(
            reverse('reports:download_report', args=['xml', 'expense'])
        ).status_code, 400)
        self.assertEqual(self.client.get(
            reverse('reports:download_report', args=['csv', 'unknown'])
        ).status_code, 400)

    def test_anonymous_download_redirects_to_login(self):
        self.client.logout()
        response = self.client.get(reverse('reports:download_report', args=['csv', 'expense']))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('users:login'), response.url)
