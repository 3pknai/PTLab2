from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from shop.forms import PurchaseForm
from shop.models import Customer, Product, Purchase


class PurchaseFormTests(TestCase):
    def test_fields_are_required(self):
        form = PurchaseForm({})
        self.assertFalse(form.is_valid())
        self.assertIn('customer_name', form.errors)
        self.assertIn('address', form.errors)

    def test_whitespace_only_values_are_rejected(self):
        form = PurchaseForm(
            {'customer_name': '   ', 'address': '   '}
        )
        self.assertFalse(form.is_valid())
        self.assertIn('customer_name', form.errors)
        self.assertIn('address', form.errors)

    def test_whitespace_is_stripped_from_valid_values(self):
        form = PurchaseForm(
            {'customer_name': '  Иванов Иван  ', 'address': '  Волгоград  '}
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['customer_name'], 'Иванов Иван')
        self.assertEqual(form.cleaned_data['address'], 'Волгоград')


class PurchaseFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(name='Чайник', price=1000)

    def test_buy_page_get(self):
        response = self.client.get(
            reverse('buy', args=[self.product.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shop/purchase_form.html')
        self.assertEqual(response.context['product'], self.product)
        self.assertContains(response, 'Чайник')
        self.assertContains(response, 'Ваше имя')

    def test_buy_page_unknown_product_is_404(self):
        response = self.client.get(reverse('buy', args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_post_creates_customer_and_first_purchase(self):
        response = self.client.post(
            reverse('buy', args=[self.product.pk]),
            {'customer_name': 'Иванов Иван', 'address': 'Волгоград'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shop/purchase_success.html')
        customer = Customer.objects.get(name='Иванов Иван')
        purchase = Purchase.objects.get()
        self.assertEqual(purchase.customer, customer)
        self.assertEqual(purchase.product, self.product)
        self.assertEqual(purchase.discount_percent, 0)
        self.assertEqual(purchase.total_price, Decimal('1000.00'))
        self.assertContains(response, 'Скидка: 0%')

    def test_existing_customer_gets_cumulative_discount(self):
        customer = Customer.objects.create(name='Иванов Иван')
        Purchase.objects.create(
            customer=customer,
            product=self.product,
            person=customer.name,
            address='Волгоград',
        )
        response = self.client.post(
            reverse('buy', args=[self.product.pk]),
            {'customer_name': 'Иванов Иван', 'address': 'Волгоград'},
        )
        purchase = Purchase.objects.order_by('-pk').first()

        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(purchase.customer, customer)
        self.assertEqual(purchase.discount_percent, 5)
        self.assertEqual(purchase.total_price, Decimal('950.00'))
        self.assertContains(response, 'Скидка: 5%')

    def test_invalid_post_creates_nothing(self):
        response = self.client.post(
            reverse('buy', args=[self.product.pk]),
            {'customer_name': 'Иванов Иван', 'address': '   '},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shop/purchase_form.html')
        self.assertIn('address', response.context['form'].errors)
        self.assertEqual(Customer.objects.count(), 0)
        self.assertEqual(Purchase.objects.count(), 0)
