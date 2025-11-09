from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import Sale, StockAdjustment, MedicineName

User = get_user_model()


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ["medicine_name", "quantity", "buying_price", "selling_price"]
        widgets = {
            "medicine_name": forms.Select(attrs={"class": "w-full border rounded-lg p-2"}),
            "quantity": forms.NumberInput(attrs={"class": "w-full border rounded-lg p-2"}),
            "buying_price": forms.NumberInput(attrs={"class": "w-full border rounded-lg p-2"}),
            "selling_price": forms.NumberInput(attrs={"class": "w-full border rounded-lg p-2"}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medicine_name'].queryset = MedicineName.objects.all()
        

class StockAdjustmentForm(forms.ModelForm):
    # Optional new medicine fields
    new_medicine_name = forms.CharField(
        max_length=255, required=False, label="New Medicine Name",
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg p-2"})
    )
    new_medicine_code = forms.CharField(
        max_length=50, required=False, label="New Medicine Code",
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg p-2"})
    )
    new_medicine_price = forms.DecimalField(
        max_digits=12, decimal_places=2, required=False, label="Price per Unit",
        widget=forms.NumberInput(attrs={"class": "w-full border rounded-lg p-2"})
    )

    class Meta:
        model = StockAdjustment
        fields = ["medicine_name", "change", "reason"]
        widgets = {
            "medicine_name": forms.Select(attrs={"class": "w-full border rounded-lg p-2"}),
            "change": forms.NumberInput(attrs={"class": "w-full border rounded-lg p-2"}),
            "reason": forms.TextInput(attrs={"class": "w-full border rounded-lg p-2"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make the dropdown optional
        self.fields['medicine_name'].required = False



class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "password1", "password2"]


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"class": "form-control"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
