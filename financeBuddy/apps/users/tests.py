from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import UserProfile


class AuthFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice', email='alice@example.com', password='StrongPass!234'
        )

    def test_login_and_signup_pages_render(self):
        self.assertEqual(self.client.get(reverse('users:login')).status_code, 200)
        self.assertEqual(self.client.get(reverse('users:signup')).status_code, 200)

    def test_signup_creates_user_and_profile(self):
        response = self.client.post(reverse('users:signup'), {
            'username': 'bob',
            'email': 'bob@example.com',
            'password': 'StrongPass!234',
            'confirmPassword': 'StrongPass!234',
        })
        self.assertRedirects(response, reverse('users:login'))
        user = User.objects.get(username='bob')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())

    def test_signup_rejects_duplicate_email(self):
        response = self.client.post(reverse('users:signup'), {
            'username': 'other',
            'email': 'alice@example.com',
            'password': 'StrongPass!234',
            'confirmPassword': 'StrongPass!234',
        })
        self.assertRedirects(response, reverse('users:signup'))
        self.assertFalse(User.objects.filter(username='other').exists())

    def test_login_by_email_and_logout(self):
        response = self.client.post(reverse('users:login'), {
            'email': 'alice@example.com',
            'password': 'StrongPass!234',
        })
        self.assertRedirects(response, reverse('dashboard:overview'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)

        response = self.client.post(reverse('users:logout'))
        self.assertRedirects(response, reverse('users:login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('users:logout')).status_code, 405)

    def test_profile_update(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('users:update_profile'), {
            'phone_number': '9800000000',
            'address': 'Kathmandu',
            'date_of_birth': '2000-01-02',
        })
        self.assertRedirects(response, reverse('users:profile'))
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.phone_number, '9800000000')
        self.assertEqual(profile.address, 'Kathmandu')
        self.assertEqual(str(profile.date_of_birth), '2000-01-02')
        self.assertEqual(self.client.get(reverse('users:profile')).status_code, 200)

    def test_change_password(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('users:change_password'), {
            'old_password': 'wrong',
            'new_password': 'NewStrongPass!234',
            'confirm_password': 'NewStrongPass!234',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Old password is incorrect.')

        response = self.client.post(reverse('users:change_password'), {
            'old_password': 'StrongPass!234',
            'new_password': 'NewStrongPass!234',
            'confirm_password': 'NewStrongPass!234',
        })
        self.assertRedirects(response, reverse('users:profile'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStrongPass!234'))
