from django import forms
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    nickname = forms.CharField(max_length=10, label="Никнейм")

    field_order = ["username", "avantar", "nickname", "password1", "password2"]