from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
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
        fields = ('phone', 'latitude', 'longitude', 'min_distance_miles', 'min_acres', 'alert_enabled')
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'min_distance_miles': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 500}),
            'min_acres': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'alert_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
