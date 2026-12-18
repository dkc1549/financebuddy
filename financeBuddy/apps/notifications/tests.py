from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Notification


class NotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.client.force_login(self.user)
        self.notification = Notification.objects.create(
            user=self.user, notification_type='Email', message='Hello'
        )

    def test_list_and_detail_render(self):
        response = self.client.get(reverse('notifications:notification_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello')

        response = self.client.get(reverse('notifications:notification_detail', args=[self.notification.pk]))
        self.assertEqual(response.status_code, 200)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.read)

    def test_mark_as_read_updates_read_field(self):
        self.assertEqual(self.client.get(
            reverse('notifications:mark_as_read', args=[self.notification.id])
        ).status_code, 405)
        response = self.client.post(reverse('notifications:mark_as_read', args=[self.notification.id]))
        self.assertRedirects(response, reverse('notifications:notification_list'))
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.read)

    def test_dashboard_context_counts_unread(self):
        Notification.objects.create(user=self.user, notification_type='Email', message='Unread')
        response = self.client.get(reverse('dashboard:overview'))
        self.assertEqual(response.context['unread_notifications_count'], 2)
