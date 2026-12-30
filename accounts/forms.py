from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm

from .models import User


class LoginForm(AuthenticationForm):
    # One generic message so the form never reveals whether an account exists.
    error_messages = {
        "invalid_login": "Invalid username or password.",
        "inactive": "Invalid username or password.",
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Enter username", "autofocus": True, "autocomplete": "username"}
        )
        self.fields["password"].widget.attrs.update(
            {"placeholder": "Enter password", "autocomplete": "current-password"}
        )


class FarmPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Current password"
        self.fields["new_password2"].label = "Confirm new password"
        for field in self.fields.values():
            field.widget.attrs.setdefault("placeholder", "••••••••")


STATUS_CHOICES = [("active", "Active"), ("inactive", "Inactive")]


class UserForm(forms.ModelForm):
    """Create or edit an administrator. Password is required on create, optional on edit."""

    status = forms.ChoiceField(choices=STATUS_CHOICES, initial="active")
    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password", "placeholder": "Set securely"}),
    )
    password2 = forms.CharField(
        label="Confirm password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password", "placeholder": "Repeat password"}),
    )

    class Meta:
        model = User
        fields = ["full_name", "username", "email", "role"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "e.g. Farm Admin"}),
            "username": forms.TextInput(attrs={"placeholder": "e.g. admin", "autocomplete": "off"}),
            "email": forms.EmailInput(attrs={"placeholder": "Optional"}),
        }
        labels = {"full_name": "Full name", "email": "Email"}

    def __init__(self, *args, request_user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request_user = request_user
        self.is_edit = bool(self.instance.pk)
        self.fields["full_name"].required = True
        self.fields["email"].required = False
        self.fields["username"].help_text = "Letters, digits and @ . + - _ only."
        self.fields["password1"].help_text = (
            "At least 8 characters. Not too common, not only numbers, not similar to the name or username."
        )
        if self.is_edit:
            self.fields["status"].initial = "active" if self.instance.is_active else "inactive"
            self.fields["password1"].required = False
            self.fields["password2"].required = False
            self.fields["password1"].label = "New password"
            self.fields["password1"].widget.attrs["placeholder"] = "Leave blank to keep current"
            self.fields["password2"].label = "Confirm new password"

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        clash = User.objects.filter(username__iexact=username).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if (p1 or p2) and p1 != p2:
            self.add_error("password2", "The two passwords do not match.")

        # Stop an owner from locking themselves out.
        if self.is_edit and self.request_user and self.instance.pk == self.request_user.pk:
            if cleaned.get("status") == "inactive":
                self.add_error("status", "You cannot deactivate your own account.")
            if cleaned.get("role") != User.Role.OWNER and not self.instance.is_superuser:
                self.add_error("role", "You cannot remove your own owner role.")
        return cleaned

    def _post_clean(self):
        # Runs after the instance has the submitted name/username, so the
        # similarity validator can compare against them.
        super()._post_clean()
        password = self.cleaned_data.get("password1")
        if password and not self.has_error("password2"):
            try:
                password_validation.validate_password(password, self.instance)
            except forms.ValidationError as exc:
                self.add_error("password1", exc)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_active = self.cleaned_data["status"] == "active"
        if self.cleaned_data.get("password1"):
            user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user
