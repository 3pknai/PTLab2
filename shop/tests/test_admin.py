from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AdminRegistrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin-password',
        )

    def test_shop_changelists_are_available(self):
        self.client.force_login(self.admin)
        for model in ('product', 'customer', 'purchase'):
            with self.subTest(model=model):
                response = self.client.get(
                    reverse(f'admin:shop_{model}_changelist')
                )
                self.assertEqual(response.status_code, 200)
