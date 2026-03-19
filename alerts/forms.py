from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, min_length=5)
    phone = forms.CharField(max_length=20, required=False)

    class Meta:
        model = User
        fields = ('email', 'password1', 'password2', 'phone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm password'})
        if 'phone' in self.fields:
            self.fields['phone'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Phone (optional)'})

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if len(email) < 5:
            raise forms.ValidationError('Email must be at least 5 characters.')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile = UserProfile.objects.create(user=user, phone=self.cleaned_data.get('phone', ''))
        return user


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = (
            'phone', 'country', 'state', 'city',
            'latitude', 'longitude',
            'notify_email', 'notify_sms',
            'min_distance_miles', 'min_acres', 'alert_enabled',
        )
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1 555-123-4567'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'United States'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'California'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'San Francisco'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': '37.7749'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': '-122.4194'}),
            'notify_email': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notify_sms': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'min_distance_miles': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 500}),
            'min_acres': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'alert_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ReportFireForm(forms.Form):
    name = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Fire name or location'}))
    latitude = forms.DecimalField(max_digits=9, decimal_places=6, widget=forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}))
    longitude = forms.DecimalField(max_digits=9, decimal_places=6, widget=forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}))
    description = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional details'}))
