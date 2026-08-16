from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    phone = forms.CharField(
        max_length=20, required=True, label='Telefon',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+998 90 123 45 67'})
    )

    class Meta:
        model = User
        fields = ['username', 'phone', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-input'})
        self.fields['password1'].widget.attrs.update({'class': 'form-input'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input'})
