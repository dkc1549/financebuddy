from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import AuditLog


class AuditLogTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')

    def test_login_creates_audit_log_and_pages_render(self):
        self.client.post(reverse('users:login'), {
            'email': 'alice@example.com',
            'password': 'StrongPass!234',
        })
        self.assertTrue(AuditLog.objects.filter(user=self.user, action_type='Login').exists())

        response = self.client.get(reverse('audit:index'))
        self.assertEqual(response.status_code, 200)
        log = AuditLog.objects.filter(user=self.user).first()
        response = self.client.get(reverse('audit:audit_log_details', args=[log.id]))
        self.assertEqual(response.status_code, 200)

    def test_profile_update_creates_audit_log(self):
        self.client.force_login(self.user)
        AuditLog.objects.all().delete()
        self.client.post(reverse('users:update_profile'), {'phone_number': '123', 'address': 'KTM'})
        self.assertTrue(AuditLog.objects.filter(user=self.user, action_type='Profile Update').exists())

    def test_logout_creates_audit_log(self):
        self.client.force_login(self.user)
        self.client.post(reverse('users:logout'))
        self.assertTrue(AuditLog.objects.filter(user=self.user, action_type='Logout').exists())
