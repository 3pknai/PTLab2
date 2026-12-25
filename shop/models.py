from decimal import ROUND_HALF_UP, Decimal

from django.db import models

from .discounts import calculate_discount


# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()


class Customer(models.Model):
    name = models.CharField(max_length=200, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def purchase_count(self) -> int:
        return self.purchases.count()

    @property
    def next_discount_percent(self) -> int:
        return calculate_discount(self.purchase_count)

    def __str__(self) -> str:
        return self.name


class Purchase(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='purchases',
        null=True,
        blank=True,
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
    unit_price = models.PositiveIntegerField(default=0, editable=False)
    discount_percent = models.PositiveIntegerField(default=0, editable=False)
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        editable=False,
    )

    def save(self, *args, **kwargs) -> None:
        if self._state.adding and self.customer is not None:
            self.unit_price = self.product.price
            self.discount_percent = calculate_discount(
                self.customer.purchase_count
            )
            price = Decimal(self.unit_price)
            percent = Decimal(100 - self.discount_percent)
            self.total_price = (price * percent / Decimal(100)).quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP,
            )
        super().save(*args, **kwargs)
