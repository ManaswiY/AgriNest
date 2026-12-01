# agrinest/accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser,Profile

class SignUpForm(UserCreationForm):
    mobile_number = forms.CharField(
        max_length=15, 
        required=True,
        label="Mobile Number",
        help_text="Enter your mobile number for OTP verification"
    )
    region = forms.CharField(max_length=100, required=False)

    class Meta:
        model = CustomUser
        fields = ('username', 'mobile_number', 'region', 'password1', 'password2')

    def clean_mobile_number(self):
        mobile_number = self.cleaned_data.get('mobile_number')
        if CustomUser.objects.filter(mobile_number=mobile_number).exists():
            raise forms.ValidationError("A user with this mobile number already exists.")
        return mobile_number

class OTPForm(forms.Form):
    otp = forms.CharField(
        max_length=6, 
        min_length=6, 
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter 6-digit OTP',
            'class': 'form-control text-center',
            'style': 'letter-spacing: 0.5rem; font-size: 1.2rem;'
        })
    )
class EditProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'mobile_number']

class EditProfileExtraForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['address', 'farm_size', 'district', 'photo']