from django import forms


class PurchaseForm(forms.Form):
    customer_name = forms.CharField(
        label='Ваше имя',
        max_length=200,
        help_text='По имени мы найдём вашу накопительную скидку.',
    )
    address = forms.CharField(label='Адрес доставки', max_length=200)
