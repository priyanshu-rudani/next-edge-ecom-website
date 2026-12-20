from django.core.exceptions import ValidationError

from allauth.account.forms import LoginForm

from .decorators import has_permissions




class MerchantLoginForm(LoginForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Email / username field
        self.fields["login"].widget.attrs.update({
            "class": "form-control dashboard-login__input",
            "id": "dashboard-login",
            "placeholder": "Enter your email or username",
            "autocomplete": "username",
        })

        # Password field
        self.fields["password"].widget.attrs.update({
            "class": "form-control dashboard-login__input",
            "id": "dashboard-password",
            "placeholder": "Enter your password",
            "autocomplete": "current-password",
        })

        # Remember-me checkbox, if enabled in the allauth form
        if "remember" in self.fields:
            self.fields["remember"].widget.attrs.update({
                "class": "form-check-input dashboard-login__remember",
                "id": "dashboard-remember",
            })


    # Handle the normal user login flow which not have access to dashboard
    def clean(self):
        cleaned_data = super().clean()

        user = getattr(self, "user", None)
        try:
            from .auth_settings import DASHBOARD_ACCESS_PERMISSIONS
        except ImportError:
            DASHBOARD_ACCESS_PERMISSIONS = ()

        if user and not has_permissions(user, DASHBOARD_ACCESS_PERMISSIONS):
            raise ValidationError(
                "The username and/or password you specified are not correct."
            )

        return cleaned_data



