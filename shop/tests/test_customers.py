from django.test import TestCase
from django.urls import reverse

from shop.models import Customer, Product, Purchase


class CustomersPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(name='Чайник', price=1000)

    def test_empty_customers_page(self):
        response = self.client.get(reverse('customers'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Покупателей пока нет.')

    def test_page_shows_purchase_count_and_next_discount(self):
        first = Customer.objects.create(name='Иванов Иван')
        second = Customer.objects.create(name='Петров Пётр')
        for _ in range(2):
            Purchase.objects.create(
                customer=first,
                product=self.product,
                address='Волгоград',
            )
        for _ in range(5):
            Purchase.objects.create(
                customer=second,
                product=self.product,
                address='Волгоград',
            )

        response = self.client.get(reverse('customers'))
        rows = {row.name: row for row in response.context['customers']}

        self.assertEqual(rows['Иванов Иван'].purchases_total, 2)
        self.assertEqual(rows['Иванов Иван'].next_discount, 10)
        self.assertEqual(rows['Петров Пётр'].purchases_total, 5)
        self.assertEqual(rows['Петров Пётр'].next_discount, 25)
        self.assertContains(response, 'Петров Пётр')
        self.assertContains(response, '25%')

    def test_index_links_to_customers(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, reverse('customers'))
