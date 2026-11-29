from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class AmountForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2, min_value=0.01,
        widget=forms.NumberInput(attrs={"step": "0.01", "placeholder": "0.00"})
    )

class TransferForm(AmountForm):
    recipient = forms.CharField(max_length=150, widget=forms.TextInput(attrs={"placeholder": "Recipient username"}))
