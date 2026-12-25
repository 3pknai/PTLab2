from django.test import SimpleTestCase

from shop.discounts import calculate_discount


class CalculateDiscountTests(SimpleTestCase):
    def test_discount_grows_with_completed_purchases(self):
        expected = {
            0: 0,
            1: 5,
            2: 10,
            3: 15,
            4: 20,
            5: 25,
            6: 25,
            100: 25,
        }
        for count, percent in expected.items():
            with self.subTest(count=count):
                self.assertEqual(calculate_discount(count), percent)

    def test_negative_count_is_rejected(self):
        with self.assertRaisesMessage(
            ValueError, "не может быть отрицательным"
        ):
            calculate_discount(-1)
