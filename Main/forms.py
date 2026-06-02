from django import forms
from django.contrib.auth.models import User
from .models import TutorProfile, CustomUser
from django.contrib.auth.forms import UserChangeForm

from django import forms
from django.contrib.auth.models import User
from .models import TutorProfile, CustomUser
from django.contrib.auth.forms import UserChangeForm

class TutorRegistrationForm(forms.ModelForm):
    class Meta:
        model = TutorProfile
        fields = ['skill', 'whatsapp_number', 'bio', 'profile_image']
        widgets = {
            'skill': forms.Select(attrs={'class': 'form-control', 'placeholder': 'Select your expertise'}),
            'whatsapp_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter WhatsApp number (e.g., 1234567890)'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell students about your teaching experience...'}),
            'profile_image': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'skill': 'What course do you want to teach?',
            'whatsapp_number': 'WhatsApp Number',
            'bio': 'Bio / Teaching Experience',
            'profile_image': 'Profile Picture',
        }
    
    def clean_whatsapp_number(self):
        number = self.cleaned_data.get('whatsapp_number')
        # Remove non-digits
        import re
        clean_number = re.sub(r'\D', '', number)
        if len(clean_number) < 10:
            raise forms.ValidationError('Please enter a valid WhatsApp number (minimum 10 digits)')
        return clean_number
    
    def clean(self):
        cleaned_data = super().clean()
        # This will be checked in the view, but we add it here as well
        return cleaned_data


class UserProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'fullname', 'phone_no', 'profile_pic']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'fullname': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_no': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_pic': forms.FileInput(attrs={'class': 'form-control'}),
        }