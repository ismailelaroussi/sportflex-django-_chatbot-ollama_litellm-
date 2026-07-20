from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'email', 'phone_number', 'address', 'city', 'postal_code', 'country', 'payment_method']
        widgets = {
            'payment_method': forms.RadioSelect(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'payment_method':
                field.widget.attrs.update({
                    'class': 'w-full border rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-accent'
                })
