import json

from django.test import Client, TestCase
from django.urls import reverse

from .models import Message


class LandingTests(TestCase):
    def test_landing_page_renders(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Finance Buddy')

    def test_submit_message_validates_and_saves(self):
        response = self.client.post(
            reverse('submit_message'),
            data=json.dumps({'name': 'Alice', 'email': 'alice@example.com', 'message': 'Hi'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(Message.objects.count(), 1)

        for payload in [
            {'name': '', 'email': 'alice@example.com', 'message': 'Hi'},
            {'name': 'Alice', 'email': 'bad-email', 'message': 'Hi'},
            {'name': 'Alice', 'email': 'alice@example.com', 'message': ''},
        ]:
            with self.subTest(payload=payload):
                response = self.client.post(
                    reverse('submit_message'),
                    data=json.dumps(payload),
                    content_type='application/json',
                )
                self.assertEqual(response.status_code, 400)
                self.assertFalse(response.json()['success'])

        self.assertEqual(Message.objects.count(), 1)

    def test_submit_message_rejects_invalid_json(self):
        response = self.client.post(
            reverse('submit_message'), data='not-json', content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_submit_message_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse('submit_message'),
            data=json.dumps({'name': 'Alice', 'email': 'alice@example.com', 'message': 'Hi'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 403)
