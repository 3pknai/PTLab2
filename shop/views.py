from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, render
from django.views.generic.edit import FormView

from .discounts import calculate_discount
from .forms import PurchaseForm
from .models import Customer, Product, Purchase


# Create your views here.
def index(request):
    products = Product.objects.all()
    context = {'products': products}
    return render(request, 'shop/index.html', context)


class PurchaseCreate(FormView):
    form_class = PurchaseForm
    template_name = 'shop/purchase_form.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = get_object_or_404(
            Product,
            pk=self.kwargs['product_id'],
        )
        return context

    def form_valid(self, form):
        product = get_object_or_404(Product, pk=self.kwargs['product_id'])
        with transaction.atomic():
            customer, _ = Customer.objects.get_or_create(
                name=form.cleaned_data['customer_name'],
            )
            self.object = Purchase.objects.create(
                customer=customer,
                product=product,
                address=form.cleaned_data['address'],
            )
        return render(
            self.request,
            'shop/purchase_success.html',
            {'purchase': self.object},
        )


def customers(request):
    rows = list(
        Customer.objects.annotate(purchases_total=Count('purchases'))
        .order_by('name')
    )
    for row in rows:
        row.next_discount = calculate_discount(row.purchases_total)
    return render(request, 'shop/customers.html', {'customers': rows})
