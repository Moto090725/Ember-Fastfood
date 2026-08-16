from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'customer_phone', 'address_text',
                  'address_lat', 'address_lng', 'comment', 'payment_method']
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-input'}),
            'customer_phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+998 90 123 45 67'}),
            'address_text': forms.TextInput(attrs={'class': 'form-input', 'placeholder': "Ko'cha, uy raqami"}),
            'address_lat': forms.HiddenInput(),
            'address_lng': forms.HiddenInput(),
            'comment': forms.Textarea(attrs={'rows': 3, 'class': 'form-textarea'}),
        }
