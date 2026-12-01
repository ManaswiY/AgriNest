from django import forms
from django.utils.translation import gettext_lazy as _

class CheckoutForm(forms.Form):
    full_name = forms.CharField(label=_("Full name"), max_length=255)
    phone = forms.CharField(label=_("Phone"), max_length=20, required=False)
    address = forms.CharField(label=_("Shipping address"), widget=forms.Textarea, required=True)
    notes = forms.CharField(label=_("Order notes"), widget=forms.Textarea, required=False)
