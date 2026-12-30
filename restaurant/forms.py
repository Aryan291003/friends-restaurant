import re

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import MenuItem, Order


class CheckoutForm(forms.ModelForm):
    age_confirm = forms.BooleanField(
        required=False, label="I am 18 or older and will show ID for alcoholic drinks")

    class Meta:
        model = Order
        fields = ["customer_name", "phone", "order_type", "address", "table_number", "notes"]
        labels = {"customer_name": "Full name", "order_type": "How would you like it?",
                  "address": "Delivery address", "table_number": "Table number",
                  "notes": "Notes for the kitchen"}

    def __init__(self, *args, has_alcohol=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_alcohol = has_alcohol
        if not has_alcohol:
            del self.fields["age_confirm"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if len(re.sub(r"\D", "", phone)) < 10:
            raise forms.ValidationError("Enter a phone number with at least 10 digits.")
        return phone

    def clean(self):
        data = super().clean()
        kind = data.get("order_type")
        if kind == Order.Type.DELIVERY and not data.get("address"):
            self.add_error("address", "Address is required for delivery.")
        if kind == Order.Type.DINE_IN and not data.get("table_number"):
            self.add_error("table_number", "Enter your table number.")
        if self.has_alcohol:
            if kind != Order.Type.DINE_IN:
                self.add_error("order_type", "Alcoholic drinks are available for dine-in only.")
            if not data.get("age_confirm"):
                self.add_error("age_confirm", "Please confirm your age.")
        return data


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ["username"]


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ["category", "name", "description", "price", "spice_level", "is_vegetarian",
                  "is_alcoholic", "is_available", "is_featured", "image_url"]
