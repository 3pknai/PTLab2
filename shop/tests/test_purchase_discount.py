from decimal import Decimal

from django.test import TestCase

from shop.models import Customer, Product, Purchase


class PurchaseDiscountTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(name='Чайник', price=1000)
        cls.customer = Customer.objects.create(name='Иванов Иван')

    def make_purchase(self, customer=None):
        return Purchase.objects.create(
            customer=customer or self.customer,
            product=self.product,
            address='Волгоград',
        )

    def test_first_purchase_has_no_discount(self):
        purchase = self.make_purchase()
        self.assertEqual(purchase.discount_percent, 0)
        self.assertEqual(purchase.unit_price, 1000)
        self.assertEqual(purchase.total_price, Decimal('1000.00'))

    def test_discount_grows_and_is_capped(self):
        discounts = []
        totals = []
        for _ in range(7):
            purchase = self.make_purchase()
            discounts.append(purchase.discount_percent)
            totals.append(purchase.total_price)

        self.assertEqual(discounts, [0, 5, 10, 15, 20, 25, 25])
        self.assertEqual(
            totals,
            [
                Decimal('1000.00'),
                Decimal('950.00'),
                Decimal('900.00'),
                Decimal('850.00'),
                Decimal('800.00'),
                Decimal('750.00'),
                Decimal('750.00'),
            ],
        )

    def test_different_customers_have_independent_discounts(self):
        second = Customer.objects.create(name='Петров Пётр')
        self.make_purchase()
        first_other = self.make_purchase(second)
        second_other = self.make_purchase(second)

        self.assertEqual(first_other.discount_percent, 0)
        self.assertEqual(second_other.discount_percent, 5)
        self.assertEqual(second.purchase_count, 2)

    def test_price_is_fixed_at_purchase_time(self):
        first = self.make_purchase()
        self.product.price = 2000
        self.product.save()
        second = self.make_purchase()
        first.refresh_from_db()

        self.assertEqual(first.unit_price, 1000)
        self.assertEqual(first.total_price, Decimal('1000.00'))
        self.assertEqual(second.unit_price, 2000)
        self.assertEqual(second.total_price, Decimal('1900.00'))

    def test_total_is_rounded_to_kopecks(self):
        product = Product.objects.create(name='Набор', price=999)
        Purchase.objects.create(
            customer=self.customer,
            product=product,
            address='Волгоград',
        )
        purchase = Purchase.objects.create(
            customer=self.customer,
            product=product,
            address='Волгоград',
        )
        self.assertEqual(purchase.total_price, Decimal('949.05'))

    def test_customer_discount_properties(self):
        self.assertEqual(str(self.customer), 'Иванов Иван')
        self.assertEqual(self.customer.next_discount_percent, 0)
        self.make_purchase()
        self.make_purchase()
        self.assertEqual(self.customer.purchase_count, 2)
        self.assertEqual(self.customer.next_discount_percent, 10)

    def test_repeated_save_does_not_recalculate_purchase(self):
        purchase = self.make_purchase()
        self.product.price = 2000
        self.product.save()
        purchase.address = 'Новый адрес'
        purchase.save()
        purchase.refresh_from_db()

        self.assertEqual(purchase.address, 'Новый адрес')
        self.assertEqual(purchase.unit_price, 1000)
        self.assertEqual(purchase.discount_percent, 0)
        self.assertEqual(purchase.total_price, Decimal('1000.00'))
