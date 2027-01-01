from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Integration


class IntegrationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass!234')
        self.other = User.objects.create_user('bob', 'bob@example.com', 'StrongPass!234')
        self.client.force_login(self.user)

    def test_pages_render_and_disconnect_only_own_integration(self):
        own = Integration.objects.create(user=self.user, provider_name='Google', access_token='x')
        other = Integration.objects.create(user=self.other, provider_name='Other', access_token='y')

        self.assertEqual(self.client.get(reverse('integrations:integration_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('integrations:connect_integration')).status_code, 200)

        response = self.client.post(reverse('integrations:disconnect_integration', args=[other.id]))
        self.assertEqual(response.status_code, 404)

        response = self.client.post(reverse('integrations:disconnect_integration', args=[own.id]))
        self.assertRedirects(response, reverse('integrations:integration_list'))
        self.assertFalse(Integration.objects.filter(pk=own.pk).exists())
