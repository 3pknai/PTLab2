from datetime import datetime

from django.test import TestCase

from shop.models import Customer, Product, Purchase


class ProductTestCase(TestCase):
    def setUp(self):
        Product.objects.create(name="book", price="740")
        Product.objects.create(name="pencil", price="50")

    def test_correctness_types(self):                   
        self.assertIsInstance(Product.objects.get(name="book").name, str)
        self.assertIsInstance(Product.objects.get(name="book").price, int)
        self.assertIsInstance(Product.objects.get(name="pencil").name, str)
        self.assertIsInstance(Product.objects.get(name="pencil").price, int)        

    def test_correctness_data(self):
        self.assertTrue(Product.objects.get(name="book").price == 740)
        self.assertTrue(Product.objects.get(name="pencil").price == 50)


class PurchaseTestCase(TestCase):
    def setUp(self):
        self.product_book = Product.objects.create(name="book", price="740")
        self.customer = Customer.objects.create(name="Ivanov")
        self.datetime = datetime.now()
        Purchase.objects.create(product=self.product_book,
                                customer=self.customer,
                                address="Svetlaya St.")

    def test_correctness_types(self):
        purchase = Purchase.objects.get(product=self.product_book)
        self.assertIsInstance(purchase.customer.name, str)
        self.assertIsInstance(purchase.address, str)
        self.assertIsInstance(purchase.date, datetime)

    def test_correctness_data(self):
        purchase = Purchase.objects.get(product=self.product_book)
        self.assertEqual(purchase.customer.name, "Ivanov")
        self.assertEqual(purchase.address, "Svetlaya St.")
        self.assertEqual(
            purchase.date.replace(microsecond=0),
            self.datetime.replace(microsecond=0),
        )
