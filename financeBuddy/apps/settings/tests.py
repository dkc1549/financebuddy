from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.finance.models import ExpenseCategory
from .models import UserSetting


class UserSettingsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.client.force_login(self.user)
        self.category = ExpenseCategory.objects.create(category_name='Food')

    def test_settings_page_creates_setting(self):
        response = self.client.get(reverse('settings:user_settings'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(UserSetting.objects.filter(user=self.user).exists())

    def test_update_settings(self):
        response = self.client.post(reverse('settings:update_settings'), {
            'currency': 'usd',
            'notification_frequency': 'Monthly',
            'default_categories': [self.category.pk],
        })
        self.assertRedirects(response, reverse('settings:user_settings'))
        setting = UserSetting.objects.get(user=self.user)
        self.assertEqual(setting.currency, 'USD')
        self.assertEqual(setting.notification_frequency, 'Monthly')
        self.assertEqual(list(setting.default_categories.all()), [self.category])

    def test_invalid_frequency_is_rejected(self):
        response = self.client.post(reverse('settings:update_settings'), {
            'currency': 'NPR', 'notification_frequency': 'Hourly',
        })
        self.assertRedirects(response, reverse('settings:user_settings'))
        self.assertEqual(UserSetting.objects.get(user=self.user).notification_frequency, 'Weekly')
