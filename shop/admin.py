from django.contrib import admin

from .models import Customer, Product, Purchase


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price')
    search_fields = ('name',)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'purchase_count', 'next_discount_percent')
    search_fields = ('name',)


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = (
        'customer',
        'product',
        'unit_price',
        'discount_percent',
        'total_price',
        'date',
    )
    list_filter = ('discount_percent', 'date')
    search_fields = ('customer__name', 'product__name')
    readonly_fields = (
        'unit_price',
        'discount_percent',
        'total_price',
        'date',
    )
