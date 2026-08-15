from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class DominovaUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role', 'manager', 'job_title')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'job_title', 'avatar', 'is_available')
