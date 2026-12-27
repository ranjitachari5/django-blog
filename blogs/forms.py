from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from blogs.models import Comment


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(
            attrs={"autofocus": True, "placeholder": "Enter username or email"}
        ),
    )

    def clean(self):
        identifier = (self.cleaned_data.get("username") or "").strip()
        password = self.cleaned_data.get("password")

        if identifier and password:
            matched_user = (
                User.objects.filter(username__iexact=identifier).first()
                or User.objects.filter(email__iexact=identifier).order_by("id").first()
            )
            username_to_auth = matched_user.username if matched_user else identifier

            self.user_cache = authenticate(
                self.request,
                username=username_to_auth,
                password=password,
            )
            if self.user_cache is None:
                raise self.get_invalid_login_error()
            self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    terms = forms.BooleanField(
        required=True,
        error_messages={"required": "Please accept the terms to continue."},
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = ""
        self.fields["password1"].help_text = (
            "At least 6 characters (letters and numbers allowed)."
        )
        self.fields["password2"].help_text = ""


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["comment"]
