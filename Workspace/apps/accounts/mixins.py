from django.contrib.auth import logout
from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ImproperlyConfigured, PermissionDenied
from django.shortcuts import resolve_url

from .decorators import has_role



class DashboardAccessMixin(AccessMixin):
    """
    Layered access control for dashboard views. Checks run in this order:

    1. Authentication: anonymous users are redirected to `login_url`.
    2. Active account: inactive users are logged out and redirected.
    3. Role: the user's role must be in `allowed_roles`.
    4. Feature permission: the user must have every permission in `required_permissions`.
    5. Denied access by an authenticated user raises PermissionDenied (403).

    Usage:
        class MerchantDashboardView(DashboardAccessMixin, TemplateView):
            template_name = "merchant/dashboard.html"
            allowed_roles = {MERCHANT_ROLE, ACCESS_ROLE}
            required_permissions = ("orders.view_order",)
    """

    login_url = "merchant_login"  # URL name or path; resolved with reverse()
    allowed_roles = frozenset()
    required_permissions = ()  # e.g. ("orders.view_order", "orders.change_order")
    permission_denied_message = ""

    def dispatch(self, request, *args, **kwargs):
        if not self.allowed_roles:
            raise ImproperlyConfigured(
                f"{self.__class__.__name__} must set allowed_roles."
            )

        user = request.user

        # 1. Authentication
        if not user.is_authenticated:
            return self.handle_no_permission()

        # 2. Active account
        if not user.is_active:
            logout(request)  # clears the session, so request.user becomes anonymous
            self.permission_denied_message = "Your account is disabled. Contact support team."
            return self.handle_no_permission()

        # 3. Role authorization
        if not has_role(user, self.allowed_roles):
            self.permission_denied_message = "Your account role does not allow access to this dashboard."
            return self.handle_no_permission()

        # 4. Feature permissions (an empty tuple always passes)
        if not user.has_perms(self.required_permissions):
            self.permission_denied_message = "You do not have the required permission to access this page."
            return self.handle_no_permission()

        # 5. All checks passed
        return super().dispatch(request, *args, **kwargs)

    def handle_no_permission(self):
        """Single place for denial responses."""
        request = self.request

        if not request.user.is_authenticated:
            return redirect_to_login(
                request.get_full_path(),
                resolve_url(self.get_login_url()),
                self.get_redirect_field_name(),
            )

        raise PermissionDenied(self.get_permission_denied_message())

    