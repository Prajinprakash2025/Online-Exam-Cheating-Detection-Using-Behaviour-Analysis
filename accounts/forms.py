from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    enrollment = forms.CharField(required=False, max_length=50)
    phone = forms.CharField(required=False, max_length=20)

    class Meta:
        model = User
        fields = ["username", "email", "enrollment", "phone", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "username": "Create a username",
            "email": "you@example.com",
            "enrollment": "Enrollment / Student ID",
            "phone": "Phone number",
            "password1": "Password",
            "password2": "Confirm password",
        }
        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{css} form-control form-control-lg".strip()
            if placeholder := placeholders.get(name):
                field.widget.attrs["placeholder"] = placeholder
