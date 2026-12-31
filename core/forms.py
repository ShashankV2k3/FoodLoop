from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import (
    UserProfile,
    DonorProfile,
    NGOProfile,
    FoodDonation,
    Pickup
)
class DonorRegistrationForm(forms.Form):

    username = forms.CharField(max_length=150)

    email = forms.EmailField()

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    phone = forms.CharField(max_length=15)

    organization_name = forms.CharField(max_length=150)

    address = forms.CharField(
        widget=forms.Textarea
    )
    def clean_password(self):
        password = self.cleaned_data['password']

        validate_password(password)

        return password

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                raise forms.ValidationError(
                    "Passwords do not match."
                )

        return cleaned_data

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email address is already registered."
            )

        return email

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken. Please choose another."
            )

        return username

class NGORegistrationForm(forms.Form):

    username = forms.CharField(max_length=150)

    email = forms.EmailField()

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    phone = forms.CharField(max_length=15)

    organization_name = forms.CharField(max_length=150)

    registration_number = forms.CharField(
        max_length=100,
        required=False
    )

    address = forms.CharField(
        widget=forms.Textarea
    )

    def clean_password(self):
        password = self.cleaned_data['password']

        validate_password(password)

        return password

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                raise forms.ValidationError(
                    "Passwords do not match."
                )

        return cleaned_data

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email address is already registered."
            )

        return email

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken. Please choose another."
            )

        return username


class UserProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = UserProfile
        fields = ['phone']

class DonorProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = DonorProfile

        fields = [
            'organization_name',
            'address',
            'location'
        ]


class NGOProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = NGOProfile

        fields = [
            'organization_name',
            'registration_number',
            'address',
            'location'
        ]

class FoodDonationForm(forms.ModelForm):

    class Meta:
        model = FoodDonation

        fields = [
            'food_name',
            'category',
            'description',
            'quantity',
            'unit',
            'prepared_at',
            'expiry_at',
            'pickup_address',
            'pickup_location',
        ]

        widgets = {
            'prepared_at': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),

            'expiry_at': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),

            'description': forms.Textarea(
                attrs={'rows': 3}
            ),

            'pickup_address': forms.Textarea(
                attrs={'rows': 3}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pickup_location'].required = True

class PickupForm(forms.ModelForm):

    class Meta:
        model = Pickup

        fields = [
            'scheduled_at',
            'notes'
        ]

        widgets = {
            'scheduled_at': forms.DateTimeInput(
                attrs={
                    'type': 'datetime-local'
                }
            )
        }